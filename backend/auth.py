"""Training identity boundary. Fixed demo tokens ONLY for localhost; no production SSO."""
import hmac
import os
from dataclasses import dataclass
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

@dataclass(frozen=True)
class Actor:
    username: str
    name: str
    department: str
    role: str

USERS={
    "employee_it": Actor("employee_it","Asha Rao","IT","requester"),
    "employee_fin": Actor("employee_fin","Vikram Shah","FINANCE","requester"),
    "employee_hr": Actor("employee_hr","Meera Das","HR","requester"),
    "employee_ops": Actor("employee_ops","Arjun Rao","OPERATIONS","requester"),
    "approver_it": Actor("approver_it","Ravi Kumar","IT","approver"),
    "approver_fin": Actor("approver_fin","Neha Singh","FINANCE","approver"),
    "approver_hr": Actor("approver_hr","Anil Das","HR","approver"),
    "approver_ops": Actor("approver_ops","Priya Sharma","OPERATIONS","approver"),
}
def demo_token(username):
    return os.environ.get("FDE_TOKEN_"+username.upper(),"demo-"+username)

demo_bearer=HTTPBearer(
    scheme_name="ServiceOpsDemoBearer",
    description="Local training only. Enter the demo token alone; Swagger adds the Bearer prefix.",
    auto_error=False,
)

def current_actor(credentials: HTTPAuthorizationCredentials | None=Depends(demo_bearer)):
    token=credentials.credentials if credentials and credentials.scheme.lower()=="bearer" else ""
    # Map server-side token to identity. Never use a role sent by the UI.
    if token:
        for username,actor in USERS.items():
            if hmac.compare_digest(token,demo_token(username)): return actor
    raise HTTPException(401,"Missing or invalid demo credentials",headers={"WWW-Authenticate":"Bearer"})

def require(actor,role):
    if actor.role!=role: raise HTTPException(403,f"{role} role required")
