# Operations Team Setup — ServiceOps AI Day 8

## New training identities

| Display identity | Demo username | Demo token | Department | Role |
|---|---|---|---|---|
| Arjun Rao | Operations requester | `employee_ops` | `OPERATIONS` | Requester |
| Priya Sharma | Operations approver | `approver_ops` | `OPERATIONS` | Approver |

The Streamlit sidebar uses the display identities. The local demo token is generated automatically by the UI. These credentials are for the localhost classroom prototype only; do not use them in production.

## Operations request categories

- Facility maintenance
- Infrastructure support
- Equipment request
- Operations incident

The Operations requester can create and track requests. The Operations approver gets an Approval queue for Operations requests only. An approved request creates a local service case; a rejected request does not.

## Run the project

Open two terminals in the project root and activate the same virtual environment in each.

Terminal 1 — API:
```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8002
```

Terminal 2 — Streamlit:
```powershell
.\.venv\Scripts\Activate.ps1
$env:FDE_API_URL="http://127.0.0.1:8002"
python -m streamlit run app.py
```

## Test the Operations workflow

1. In the Streamlit sidebar, select **Arjun Rao | Operations requester**.
2. Open **Request workspace**.
3. Select a category such as **Facility maintenance**.
4. Enter a business justification of at least 20 characters and submit.
5. Switch the Training identity to **Priya Sharma | Operations approver**.
6. Open **Approval queue**, review the evidence and rationale, and approve or reject.
7. Switch back to the requester and open **Request tracking** to verify the result.

## Safety and scope

- Operations-only request categories are enforced by the backend, not just hidden in the UI.
- Operations approval is department-scoped and must be performed by a separate approver identity.
- Approval creates a service case receipt only. It does not perform maintenance, buy equipment, or grant access.
- Existing IT, Finance, and HR identities and workflows are retained.


## Department comparison dashboard

The Overview page includes a four-department comparison (IT, Finance, HR, Operations), a graphical comparison table, and individual department buttons. Counts are calculated from the configured SQLite database. The default database is `data/day8_practical_001.db`; set `FDE_DB_PATH` only if you intentionally want to use a different database.

To add fictional classroom examples to an existing local database, run `python seed_demo.py` once from the project root. The script uses stable request IDs and skips records already present. It does not contact external systems. Back up your database before running demo seeding.
