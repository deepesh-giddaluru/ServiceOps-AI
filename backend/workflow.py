"""Controlled agent workflow: read tools -> validated proposal -> independent decision -> atomic case."""
import hashlib, json, time, uuid
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from . import db, retrieval
from .auth import require
from .models import Plan

POLICY_BY_INTENT={
    "VPN_ACCESS":("IT-101","IT-102"),
    "DEVICE_REMEDIATION":("IT-102",),
    "HARDWARE_REPLACEMENT":("IT-103",),
    "SOFTWARE_ACCESS":("IT-105",),
    "INCIDENT":("IT-104","IT-106"),
    "FACILITY_MAINTENANCE":("OPS-401",),
    "INFRASTRUCTURE_SUPPORT":("OPS-402",),
    "EQUIPMENT_REQUEST":("OPS-403",),
    "OPERATIONS_INCIDENT":("OPS-404","IT-104"),
}
TARGET_HOURS={"P1":1,"P2":4,"P3":24}

def digest(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def own_scope(actor):
    return ("requester = ?",actor.username) if actor.role=="requester" else ("department = ?",actor.department)

def read_assets(actor):
    assets=json.loads((retrieval.DATA/"assets.json").read_text(encoding="utf-8"))
    return [a for a in assets if (a["owner"]==actor.username if actor.role=="requester" else a["department"]==actor.department)]

def lookup_asset(actor,asset_id):
    found=next((a for a in read_assets(actor) if a["id"]==asset_id),None)
    if not found: raise HTTPException(404,"Asset not found within your authorized scope")
    return found

def answer(actor,question,trace):
    start=time.perf_counter()
    evidence=retrieval.retrieve(question,actor)
    generated=retrieval.synthesize(question,evidence)
    latency=int((time.perf_counter()-start)*1000)
    with db.transaction(True) as con:
        con.execute("INSERT INTO answers VALUES(?,?,?,?,?,?,?)",
                    (trace,actor.username,actor.department,generated["mode"],len(evidence),latency,db.now()))
        db.audit(con,actor,trace,"KNOWLEDGE_QUERY",trace,{"mode":generated["mode"],"evidence_ids":[d["id"] for d in evidence],"latency_ms":latency})
    return {**generated,"evidence":evidence,"trace_id":trace,"latency_ms":latency,
            "steps":[{"stage":"Scope filter","status":"PASS"},{"stage":"Retrieve authorized evidence","status":"PASS" if evidence else "NO_MATCH"},
                     {"stage":"Answer generation","status":generated["mode"]}]}

def build_payload(actor,plan):
    # User selects an allowlisted intent; the workflow chooses tools, not arbitrary model calls.
    operations_intents={"FACILITY_MAINTENANCE","INFRASTRUCTURE_SUPPORT","EQUIPMENT_REQUEST","OPERATIONS_INCIDENT"}
    if plan.intent in operations_intents and actor.department!="OPERATIONS":
        raise HTTPException(403,"This request type is available only to the Operations department")
    asset=None
    if plan.intent in ("VPN_ACCESS","DEVICE_REMEDIATION","HARDWARE_REPLACEMENT") and not plan.asset_id:
        raise HTTPException(422,"An asset ID is required for this action")
    if plan.asset_id: asset=lookup_asset(actor,plan.asset_id)
    if plan.intent=="VPN_ACCESS" and asset["compliance"]!="COMPLIANT":
        raise HTTPException(409,"Device is not compliant; prepare DEVICE_REMEDIATION instead")
    if plan.intent=="SOFTWARE_ACCESS" and not plan.application:
        raise HTTPException(422,"Application name required")
    if plan.intent!="INCIDENT" and plan.priority!="P3":
        raise HTTPException(422,"Only incident requests may use P1 or P2")
    authorized={d["id"]:d for d in retrieval.docs_for(actor)}
    policy_ids=list(POLICY_BY_INTENT[plan.intent])
    # Department-restricted policy can only be attached for authorized Finance user.
    if plan.intent=="SOFTWARE_ACCESS" and plan.application.lower()=="ledgerpro":
        if actor.department!="FINANCE": raise HTTPException(403,"This application requires Finance scope")
        policy_ids.append("FIN-201")
    evidence=[{k:authorized[id][k] for k in ("id","title","version","section","text")} for id in policy_ids]
    return {
        "request":plan.model_dump(),"requester":actor.username,"department":actor.department,
        "asset":asset,"evidence":evidence,"risk":"HIGH" if plan.intent=="VPN_ACCESS" or plan.priority=="P1" else "STANDARD",
        "execution":"CREATE_SERVICE_CASE_ONLY","target_hours":TARGET_HOURS[plan.priority],
        "steps":[{"tool":"validate_intent","status":"PASS"},{"tool":"policy_evidence","status":"PASS"},
                 {"tool":"asset_lookup","status":"PASS" if asset else "NOT_REQUIRED"},
                 {"tool":"approval_gate","status":"WAITING"}]
    }

def create_proposal(actor,plan,trace):
    require(actor,"requester")
    with db.transaction(True) as con:
        current=con.execute("SELECT * FROM proposals WHERE id=?",(plan.request_id,)).fetchone()
        if current:
            if current["requester"]!=actor.username: raise HTTPException(409,"Request ID unavailable")
            existing=db.proposal(current)
            if existing["payload"]["request"]!=plan.model_dump(): raise HTTPException(409,"Request ID already used with different payload")
            return existing
        payload=build_payload(actor,plan)
        version=digest(payload)
        con.execute("INSERT INTO proposals(id,requester,department,payload,version,status,created) VALUES(?,?,?,?,?,'PENDING',?)",
                    (plan.request_id,actor.username,actor.department,json.dumps(payload,sort_keys=True),version,db.now()))
        db.audit(con,actor,plan.request_id,"PROPOSAL_CREATED",trace,{"version":version,"risk":payload["risk"],"evidence_ids":[e["id"] for e in payload["evidence"]]})
        return db.proposal(con.execute("SELECT * FROM proposals WHERE id=?",(plan.request_id,)).fetchone())

def decide(actor,request_id,decision,trace):
    require(actor,"approver")
    with db.transaction(True) as con:
        row=con.execute("SELECT * FROM proposals WHERE id=? AND department=?",(request_id,actor.department)).fetchone()
        if not row: raise HTTPException(404,"Proposal not found within your department")
        if row["requester"]==actor.username: raise HTTPException(403,"Independent approver required")
        payload=json.loads(row["payload"])
        if decision.version!=row["version"] or digest(payload)!=row["version"]:
            raise HTTPException(409,"Stale or modified proposal; reload before deciding")
        if row["status"]!="PENDING":
            same=(row["approver"]==actor.username and row["decision_reason"]==decision.reason and
                  ((row["status"]=="SUBMITTED" and decision.decision=="APPROVE") or (row["status"]=="REJECTED" and decision.decision=="REJECT")))
            if not same: raise HTTPException(409,"Proposal already decided")
            case=con.execute("SELECT * FROM cases WHERE proposal_id=?",(request_id,)).fetchone()
            return {"proposal":db.proposal(row),"case":dict(case) if case else None,"replayed":True}
        case=None; status="REJECTED"
        if decision.decision=="APPROVE":
            # Refresh the underlying policy+inventory at execution to catch drift.
            from .auth import USERS
            orig=USERS[row["requester"]]
            updated=build_payload(orig,Plan.model_validate(payload["request"]))
            if digest(updated)!=row["version"]: raise HTTPException(409,"Policy or asset evidence changed; create a new request ID")
            case_id="CASE-"+uuid.uuid4().hex[:12].upper()
            timestamp=db.now()
            due=(datetime.now(timezone.utc)+timedelta(hours=payload["target_hours"])).isoformat(timespec="seconds")
            info=payload["request"]
            con.execute("INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     (case_id,request_id,row["requester"],row["department"],info["intent"],info["priority"],
                      "OPEN",timestamp,due,None,timestamp))
            status="SUBMITTED"
            case=dict(con.execute("SELECT * FROM cases WHERE id=?",(case_id,)).fetchone())
        con.execute("UPDATE proposals SET status=?,approver=?,decision_reason=?,decided=? WHERE id=?",
                    (status,actor.username,decision.reason,db.now(),request_id))
        db.audit(con,actor,request_id,"APPROVED_AND_CASE_CREATED" if case else "REJECTED",trace,{"version":row["version"],"case_id":case["id"] if case else None})
        return {"proposal":db.proposal(con.execute("SELECT * FROM proposals WHERE id=?",(request_id,)).fetchone()),"case":case,"replayed":False}

def list_proposals(actor):
    clause,value=own_scope(actor)
    with db.transaction() as con:
        return [db.proposal(r) for r in con.execute(f"SELECT * FROM proposals WHERE {clause} ORDER BY created DESC,id",(value,))]

def list_cases(actor):
    clause,value=own_scope(actor)
    with db.transaction() as con:
        return db.rows(con.execute(f"SELECT * FROM cases WHERE {clause} ORDER BY created DESC,id",(value,)))
