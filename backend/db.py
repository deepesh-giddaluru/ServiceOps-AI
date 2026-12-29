"""SQLite repository: transactional writes and database-enforced uniqueness."""
import json, os, sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

DEFAULT=Path(__file__).resolve().parents[1]/"data"/"day8_practical_001.db"
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def connect():
    path=Path(os.environ.get("FDE_DB_PATH",str(DEFAULT)))
    path.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(path,timeout=10)
    con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=10000")
    return con

@contextmanager
def transaction(write=False):
    con=connect()
    try:
        if write: con.execute("BEGIN IMMEDIATE")
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally: con.close()

def init_db():
    with transaction() as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.executescript("""
        CREATE TABLE IF NOT EXISTS proposals(
          id TEXT PRIMARY KEY, requester TEXT NOT NULL, department TEXT NOT NULL,
          payload TEXT NOT NULL, version TEXT NOT NULL, status TEXT NOT NULL
          CHECK(status IN('PENDING','REJECTED','SUBMITTED')), created TEXT NOT NULL,
          approver TEXT, decision_reason TEXT, decided TEXT);
        CREATE TABLE IF NOT EXISTS cases(
          id TEXT PRIMARY KEY, proposal_id TEXT UNIQUE NOT NULL REFERENCES proposals(id),
          requester TEXT NOT NULL, department TEXT NOT NULL, intent TEXT NOT NULL,
          priority TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN('OPEN','IN_PROGRESS','RESOLVED')),
          created TEXT NOT NULL, first_response_due TEXT NOT NULL,
          first_response_at TEXT, updated TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(
          event_id INTEGER PRIMARY KEY AUTOINCREMENT, trace_id TEXT NOT NULL, actor TEXT NOT NULL,
          department TEXT NOT NULL, entity_id TEXT NOT NULL, event TEXT NOT NULL,
          details TEXT NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS answers(
          trace_id TEXT PRIMARY KEY, requester TEXT NOT NULL, department TEXT NOT NULL,
          mode TEXT NOT NULL, evidence_count INTEGER NOT NULL, latency_ms INTEGER NOT NULL, created TEXT NOT NULL);
        """)
def audit(con,actor,entity_id,event,trace_id,details=None):
    con.execute("INSERT INTO audit(trace_id,actor,department,entity_id,event,details,created) VALUES(?,?,?,?,?,?,?)",
                (trace_id,actor.username,actor.department,entity_id,event,json.dumps(details or {},sort_keys=True),now()))

def rows(cur): return [dict(r) for r in cur.fetchall()]
def proposal(row):
    result=dict(row); result["payload"]=json.loads(result["payload"]); return result
