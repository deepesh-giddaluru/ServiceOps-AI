"""Populate fictional cases using the same business workflow (run once on local demo DB)."""
from backend import db, workflow
from backend.auth import USERS
from backend.models import Plan,Decision
import uuid
def trace():return "seed-"+uuid.uuid4().hex
def run():
    db.init_db()
    records=[
       ("SEED-IT-001","employee_it","approver_it","VPN_ACCESS","LT-1001",None,"P3","OPEN"),
       ("SEED-IT-002","employee_it","approver_it","DEVICE_REMEDIATION","LT-1002",None,"P3","OPEN"),
       ("SEED-IT-003","employee_it","approver_it","INCIDENT",None,None,"P1","OPEN"),
       ("SEED-IT-004","employee_it","approver_it","HARDWARE_REPLACEMENT","LT-1001",None,"P3","PENDING"),
       ("SEED-IT-005","employee_it","approver_it","SOFTWARE_ACCESS",None,"Analytics Studio","P3","REJECTED"),
       ("SEED-FIN-001","employee_fin","approver_fin","SOFTWARE_ACCESS",None,"LedgerPro","P3","PENDING"),
       ("SEED-FIN-002","employee_fin","approver_fin","VPN_ACCESS","LT-2001",None,"P3","OPEN"),
       ("SEED-HR-001","employee_hr","approver_hr","INCIDENT",None,None,"P2","OPEN"),
       ("SEED-OPS-001","employee_ops","approver_ops","FACILITY_MAINTENANCE",None,None,"P3","OPEN"),
       ("SEED-OPS-002","employee_ops","approver_ops","EQUIPMENT_REQUEST",None,None,"P3","REJECTED"),
       ("SEED-OPS-003","employee_ops","approver_ops","OPERATIONS_INCIDENT",None,None,"P3","PENDING"),
    ]
    for rid,user,approver,intent,asset,application,priority,target in records:
        with db.transaction() as con:
            if con.execute("SELECT 1 FROM proposals WHERE id=?",(rid,)).fetchone():continue
        p=workflow.create_proposal(USERS[user],Plan(request_id=rid,intent=intent,asset_id=asset,application=application,
            priority=priority,justification="Synthetic customer rollout scenario for training and service review."),trace())
        if target=="PENDING":continue
        result=workflow.decide(USERS[approver],rid,Decision(version=p["version"],decision="REJECT" if target=="REJECTED" else "APPROVE",reason="Synthetic independent decision for classroom simulation."),trace())
    print("Seed complete. Demo records are fictional; no external systems were contacted.")
if __name__=="__main__":run()
