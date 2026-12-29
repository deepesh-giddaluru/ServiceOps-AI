from contextlib import asynccontextmanager
import uuid, time
from fastapi import FastAPI, Depends, Request
from .auth import current_actor, Actor
from .models import Ask, Plan, Decision, Triage
from . import db, workflow, agent

@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield

app=FastAPI(title="ServiceOps AI Day 8 Workbench",version="1.0.0",lifespan=lifespan,
            description="Day 8 local UI and application integration lab. No external actions.")

AUTH_RESPONSES={401: {"description": "Missing or invalid demo credentials"}}

@app.middleware("http")
async def trace_middleware(request:Request,call_next):
    request.state.trace=uuid.uuid4().hex
    start=time.perf_counter()
    res=await call_next(request)
    res.headers["X-Request-ID"]=request.state.trace
    res.headers["X-Elapsed-Ms"]=str(int((time.perf_counter()-start)*1000))
    return res

@app.get("/health")
def health():
    with db.transaction() as con: con.execute("SELECT 1").fetchone()
    return {"status":"ready","service":"ServiceOps AI"}

@app.get("/v1/me",responses=AUTH_RESPONSES)
def me(actor:Actor=Depends(current_actor)): return actor

@app.post("/v1/knowledge/query",responses=AUTH_RESPONSES)
def query(body:Ask,request:Request,actor:Actor=Depends(current_actor)):
    return workflow.answer(actor,body.question,request.state.trace)

@app.post("/v1/agent/triage",responses=AUTH_RESPONSES)
def triage(body:Triage,request:Request,actor:Actor=Depends(current_actor)):
    result=agent.recommend(actor,body.task)
    with db.transaction(True) as con:
        db.audit(con,actor,request.state.trace,"AGENT_TRIAGE",request.state.trace,{"mode":result["mode"],"intent":result["intent"],"asset_id":result["asset_id"]})
    return {**result,"trace_id":request.state.trace}

@app.get("/v1/assets",responses=AUTH_RESPONSES)
def assets(actor:Actor=Depends(current_actor)): return workflow.read_assets(actor)

@app.post("/v1/proposals",responses=AUTH_RESPONSES)
def propose(body:Plan,request:Request,actor:Actor=Depends(current_actor)):
    return workflow.create_proposal(actor,body,request.state.trace)

@app.get("/v1/proposals",responses=AUTH_RESPONSES)
def proposals(actor:Actor=Depends(current_actor)): return workflow.list_proposals(actor)

@app.post("/v1/proposals/{request_id}/decision",responses=AUTH_RESPONSES)
def decide(request_id:str,body:Decision,request:Request,actor:Actor=Depends(current_actor)):
    return workflow.decide(actor,request_id,body,request.state.trace)

@app.get("/v1/cases",responses=AUTH_RESPONSES)
def cases(actor:Actor=Depends(current_actor)): return workflow.list_cases(actor)


@app.get("/v1/analytics/departments",responses=AUTH_RESPONSES)
def department_analytics(actor:Actor=Depends(current_actor)):
    """Return department-level aggregate counts only; never expose employee/requester details."""
    departments=("IT","FINANCE","HR","OPERATIONS")
    with db.transaction() as con:
        proposal_rows=con.execute(
            "SELECT department, status, COUNT(*) AS total FROM proposals GROUP BY department, status"
        ).fetchall()
        case_rows=con.execute(
            "SELECT department, COUNT(*) AS total FROM cases GROUP BY department"
        ).fetchall()
    summary={d:{"department":d,"total_requests":0,"pending":0,"approved":0,
                "rejected":0,"service_cases":0} for d in departments}
    for row in proposal_rows:
        item=summary.get(row["department"])
        if item is None:
            continue
        item["total_requests"] += row["total"]
        if row["status"]=="PENDING":
            item["pending"] += row["total"]
        elif row["status"]=="SUBMITTED":
            item["approved"] += row["total"]
        elif row["status"]=="REJECTED":
            item["rejected"] += row["total"]
    for row in case_rows:
        if row["department"] in summary:
            summary[row["department"]]["service_cases"]=row["total"]
    return list(summary.values())
