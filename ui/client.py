"""Typed transport boundary: no Streamlit direct SQLite access."""
import os
import httpx

class ApiError(Exception):
    def __init__(self,status,message,trace=None):
        self.status,self.message,self.trace=status,message,trace
        super().__init__(message)
class ServiceClient:
    def __init__(self,token):
        self.base=os.getenv("FDE_API_URL","http://127.0.0.1:8000").rstrip("/")
        self.token=token
    def call(self,method,path,body=None):
        try:
            with httpx.Client(timeout=httpx.Timeout(30,connect=3),trust_env=False) as client:
                res=client.request(method,self.base+path,headers={"Authorization":"Bearer "+self.token},json=body)
        except httpx.TimeoutException as e: raise ApiError(0,"The service timed out. Retry using the same request ID.") from e
        except httpx.RequestError as e: raise ApiError(0,"Backend is unavailable. Start the API and retry.") from e
        trace=res.headers.get("X-Request-ID")
        if res.is_error:
            try:
                detail=res.json().get("detail","Request failed")
                if isinstance(detail,list): detail="; ".join(x.get("msg","Invalid input") for x in detail)
            except ValueError: detail="The service returned an invalid error response."
            raise ApiError(res.status_code,detail,trace)
        try: return res.json()
        except ValueError as e: raise ApiError(502,"The service returned invalid JSON.",trace) from e
    def get(self,path): return self.call("GET",path)
    def post(self,path,body): return self.call("POST",path,body)
