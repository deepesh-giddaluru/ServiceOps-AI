# ServiceOps AI – Day 8 Integration Lab

**AI-Powered Service Operations, Knowledge Retrieval & Department-Based Approval System**

ServiceOps AI is a full-stack AI-assisted service operations prototype designed to streamline service request intake, retrieve authorized organizational policies, manage department-wise approvals, and track service cases.

The application demonstrates how AI, policy retrieval, workflow automation, and independent approval mechanisms can work together in an enterprise-style environment.

## 🚀 Project Highlights

- **Four-Department Management:** IT, Finance, HR, and Operations.
- **AI Knowledge Copilot:** Retrieves authorized policy information and provides evidence-based answers.
- **Intelligent Request Intake:** AI-assisted request analysis and validation.
- **Independent Approval Workflow:** Separate requester and approver identities.
- **Approval Management:** Approve or reject submitted requests with decision rationale.
- **Department Comparison:** Compare requests, pending approvals, approved requests, rejected requests, and service cases.
- **Department Performance Analysis:** View individual department metrics.
- **Request Tracking:** Track request status and decision history.
- **Service Case Management:** Create service cases following the approval workflow.
- **SQLite Database:** Persistent storage for demonstration records.
- **Demo Data:** Includes fictional identities and sample organizational records.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| Data Processing | Pandas |
| Data Validation | Pydantic |
| HTTP Client | HTTPX |
| Database | SQLite |
| Knowledge Retrieval | Policy-based RAG |
| Version Control | Git & GitHub |

## 📸 Application Screenshots

### 1. Service Overview – Four-Department Comparative Analysis

Displays an overall comparison of IT, Finance, HR, and Operations departments.

![Service Overview](screenshots/01-service-overview.webp)

### 2. Department Performance Analysis

Provides individual department metrics and performance breakdowns.

![Department Analysis](screenshots/02-department-analysis.webp)

### 3. AI Knowledge Copilot

Allows users to ask organizational policy and service-related questions.

![Knowledge Copilot](screenshots/03-knowledge-copilot.webp)

### 4. Policy Evidence and Source References

Displays retrieved policy information and supporting evidence.

![Policy Evidence](screenshots/04-policy-evidence.webp)

### 5. Request Workspace

Allows users to submit validated service requests for review.

![Request Workspace](screenshots/05-request-workspace.webp)

### 6. Independent Approval Queue

Enables authorized approvers to approve or reject requests with a decision rationale.

![Approval Queue](screenshots/06-approval-queue.webp)

### 7. Decision History

Displays approval decisions, request statuses, and service-case information.

![Decision History](screenshots/07-decision-history.webp)

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.13
- Visual Studio Code
- Git
- pip

### Step 1: Clone the Repository

```bash
git clone https://github.com/deepesh-giddaluru/ServiceOps-AI.git
```

### Step 2: Navigate to the Project

```bash
cd ServiceOps-AI
```

### Step 3: Create a Virtual Environment

```bash
py -3.13 -m venv .venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Start the Backend API

Open Terminal 1:

```bash
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8002
```

### Step 7: Start the Streamlit Application

Open Terminal 2 in the same project folder and activate the same virtual environment.

```powershell
.\.venv\Scripts\Activate.ps1
```

Run:

```bash
python -m streamlit run app.py
```

The Streamlit application will open in your browser.

## 🏢 Departments

The application supports four departments:

1. IT
2. Finance
3. HR
4. Operations

Each department has its own requester and independent approver demonstration identities.

## 🔄 Application Workflow

1. User selects a demonstration identity.
2. User accesses the Knowledge Copilot to retrieve authorized policy information.
3. User submits a service request.
4. The system validates the proposed request.
5. The request enters the approval workflow.
6. An independent approver reviews the request.
7. The approver approves or rejects the request with a rationale.
8. Approved requests can proceed to service-case creation.
9. Request status and decision history are tracked.

## 📊 Key Functional Modules

| Module | Description |
|---|---|
| Service Overview | Overall dashboard and department comparison |
| Knowledge Copilot | AI-assisted policy retrieval |
| Request Workspace | Request creation and validation |
| Approval Queue | Independent approval and rejection |
| Request Tracking | Request status and decision history |
| Department Analysis | Department-level performance metrics |

## 📁 Project Structure

```text
ServiceOps-AI/
│
├── .streamlit/
│   └── config.toml
│
├── backend/
│   ├── __init__.py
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
├── screenshots/
│
├── app.py
├── requirements.txt
├── seed_demo.py
├── student_adapters.py
├── OPERATIONS_SETUP.md
├── README.md
└── .gitignore
```

## 🔐 Demo Data and Security Notice

This project is a local training and demonstration prototype.

- Uses fictional employee identities.
- Uses sample organizational policies and requests.
- Contains demonstration approval records.
- Does not use real employee or organizational data.
- Demonstration credentials are intended only for local testing.

Do not add passwords, API keys, access tokens, or confidential information to the public repository.

## 🎯 Project Objectives

- Demonstrate practical AI integration in enterprise workflows.
- Implement policy-based knowledge retrieval.
- Build department-level request and approval management.
- Demonstrate independent approval mechanisms.
- Provide comparative operational analytics.
- Integrate frontend and backend services using Python.

## 👨‍💻 Developer

**Deepesh Giddaluru**

B.Tech – Computer Science and Engineering

**GitHub:** https://github.com/deepesh-giddaluru

**LinkedIn:** https://www.linkedin.com/in/deepesh-giddaluru/

## 📌 Project Information

**Project:** ServiceOps AI  
**Version:** 1.0  
**Category:** AI + Full Stack Development  
**Project Type:** Training / Demonstration Prototype  
**Status:** Implemented – Local Demonstration

---

⭐ If you find this project interesting, consider giving the repository a star!


## 📸 Application Screenshots

### 1. Service Overview
![Service Overview](./screenshots/01-service-overview.png)

### 2. Department Analysis
![Department Analysis](./screenshots/02-department-analysis.png)

### 3. Knowledge Copilot
![Knowledge Copilot](./screenshots/03-knowledge-copilot.png)

### 4. Policy Evidence
![Policy Evidence](./screenshots/04-policy-evidence.png)

### 5. Request Workspace
![Request Workspace](./screenshots/05-request-workspace.png)

### 6. Approval Queue
![Approval Queue](./screenshots/06-approval-queue.png)

### 7. Decision History
![Decision History](./screenshots/07-decision-history.png)
