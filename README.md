# ServiceOps AI – Intelligent Service Operations Management Platform

An AI-powered Service Operations Management Platform designed to streamline service requests, automate request triage, retrieve organizational policies, manage department-level approvals, and track service operations through an interactive dashboard.

## Overview

ServiceOps AI combines Artificial Intelligence, workflow automation, backend APIs, and data analytics to simplify enterprise service management.

The application provides a centralized workspace where employees can submit requests, departments can manage approvals, and administrators can monitor operational performance.

## Key Features

### 1. AI-Powered Request Management
- AI-assisted request triage.
- Validated service request intake.
- Intelligent request categorization.
- Policy-based request assistance.

### 2. Department Management
Supports four departments:
- Information Technology (IT)
- Finance
- Human Resources (HR)
- Operations

### 3. Approval Workflow
- Department-specific request handling.
- Requester and independent approver demo identities.
- Pending request tracking.
- Approval and rejection management.

### 4. Analytics Dashboard
- Pending requests overview.
- Approved requests metrics.
- Rejected requests metrics.
- Service-case tracking.
- Department-wide graphical comparison.
- Individual department analysis.

### 5. Knowledge and Policy Retrieval
- Organizational policy retrieval.
- Knowledge-assisted request handling.
- Structured policy and asset data.

### 6. Database Management
- SQLite database integration.
- Persistent application data.
- Fictional demonstration data.
- Service request and case tracking.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Programming Language | Python |
| Database | SQLite |
| Data Analysis | Pandas |
| Data Visualization | Altair |
| API Server | Uvicorn |
| Data Validation | Pydantic |
| Version Control | Git & GitHub |

## Project Architecture

```text
ServiceOps-AI/
│
├── backend/
│   ├── adapters.py
│   ├── agent.py
│   ├── api.py
│   ├── auth.py
│   ├── db.py
│   ├── models.py
│   ├── retrieval.py
│   └── workflow.py
│
├── data/
│   ├── assets.json
│   └── policies.json
│
├── ui/
│   ├── __init__.py
│   └── client.py
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── requirements.txt
├── seed_demo.py
├── student_adapters.py
├── OPERATIONS_SETUP.md
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Visual Studio Code

### Step 1: Clone the repository

```bash
git clone https://github.com/deepesh-giddaluru/ServiceOps-AI.git
```

```bash
cd ServiceOps-AI
```

### Step 2: Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

### Step 3: Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Running the Application

The application uses two terminals.

### Terminal 1 – Start FastAPI Backend

```bash
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8003
```

Backend URL:

`http://127.0.0.1:8003`

### Terminal 2 – Start Streamlit Frontend

Activate the virtual environment in the second terminal and run:

```powershell
$env:FDE_API_URL="http://127.0.0.1:8003"
```

Start Streamlit:

```bash
python -m streamlit run app.py
```

Frontend URL:

`http://localhost:8501`

## Department Comparison

ServiceOps AI supports operational comparisons across four departments:

1. IT
2. Finance
3. HR
4. Operations

The dashboard provides department-level insights and request status metrics to support operational monitoring.

## Future Enhancements

- Advanced AI-powered knowledge assistant.
- Role-based authentication enhancements.
- Real-time operational notifications.
- Cloud deployment.
- Advanced analytics and reporting.
- Enterprise integrations.

## Project Information

**Project Name:** ServiceOps AI

**Project Type:** AI + Full Stack Application

**Development Focus:** Intelligent Service Operations Management

**Repository:** [ServiceOps-AI](https://github.com/deepesh-giddaluru/ServiceOps-AI)

**Developer:** Giddaluru Venkata Deepesh

## Disclaimer

This project is a local training and demonstration prototype. Demo identities and fictional data are intended for development and evaluation purposes, not production use.

## License

No open-source license has been specified yet. All rights are reserved by the repository owner unless a license is added.

## Application Screenshots

### 1. Service Overview
![Service Overview](screenshots/01-service-overview.webp)

### 2. Department Analysis
![Department Analysis](screenshots/02-department-analysis.webp)

### 3. Knowledge Copilot
![Knowledge Copilot](screenshots/03-knowledge-copilot.webp)

### 4. Policy Evidence
![Policy Evidence](screenshots/04-policy-evidence.webp)

### 5. Request Workspace
![Request Workspace](screenshots/05-request-workspace.webp)

### 6. Approval Queue
![Approval Queue](screenshots/06-approval-queue.webp)

### 7. Decision History
![Decision History](screenshots/07-decision-history.webp)
