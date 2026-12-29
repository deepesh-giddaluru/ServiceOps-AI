# ServiceOps AI — Day 8 Workbench

A local training prototype for AI-assisted service intake, policy retrieval, department-scoped approvals, and service-case tracking.

## Highlights
- Four departments: IT, Finance, HR, and Operations.
- Requester and independent approver demo identities for each department.
- AI-assisted triage and validated request intake.
- Department-wide graphical comparison table with separate department detail buttons.
- Pending, approved, rejected, and service-case metrics.
- SQLite persistence and fictional demo data.

## Quick start (Windows PowerShell)
Open two terminals in this folder. Use the same Python 3.13 virtual environment in both.

**Terminal 1 — API**
```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8002
```

**Terminal 2 — Streamlit**
```powershell
.\.venv\Scripts\Activate.ps1
$env:FDE_API_URL="http://127.0.0.1:8002"
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Database and sample records
The default database is `data/day8_practical_001.db`. Back it up before experimenting. To insert fictional training requests across the four departments, run `python seed_demo.py` once from the project root. Existing seed IDs are skipped on subsequent runs.

## Demo identities
The Streamlit sidebar lists the requester and approver identities. Demo tokens are local training credentials only. This project is not production SSO and must not be exposed publicly without replacing its authentication and security controls.

## Requirements
Install dependencies with `python -m pip install -r requirements.txt`. Python 3.13 is recommended for the supplied local environment.
