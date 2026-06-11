# Enterprise Healthcare CSR Assistant

An enterprise-style healthcare customer service assistant that routes CSR questions across eligibility, coordination of benefits, benefits, claims, prior authorization, and supervisor review workflows.

## Features

- Deterministic intent routing for healthcare CSR questions
- Eligibility-first checks before downstream benefit and COB workflows
- Benefits responses with policy evidence and citations
- Claims and prior authorization status lookups
- Human review queue for ambiguous, denied, pending, or unsupported cases
- SQLite audit trail for runs, feedback, reviews, and dashboard metrics
- Streamlit CSR and Supervisor views
- FastAPI backend for API-based integration
- Adapter layer that keeps mock data separate from workflow logic

## Project Structure

```text
.
|-- adapters/        Data adapter interfaces and mock implementations
|-- api/             FastAPI backend
|-- clients/         API client helpers
|-- data/            Mock healthcare data
|-- models/          Pydantic and domain models
|-- orchestrator/    Intent classifier and workflow orchestrator
|-- services/        Business logic services
|-- tests/           Unit and workflow tests
|-- ui/              Streamlit frontend
|-- utils/           Shared utilities
|-- app.py           Command-line smoke runner
`-- requirements.txt Python dependencies
```

## Quick Start

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run tests

```powershell
python -m pytest tests
```

### 4. Run the smoke check

```powershell
python app.py
```

### 5. Run the FastAPI backend

```powershell
python -m uvicorn api.main:app --reload --port 8000
```

API docs are available at:

```text
http://localhost:8000/docs
```

### 6. Run the Streamlit UI

```powershell
streamlit run ui/streamlit_app.py
```

If the default Streamlit port is busy, choose another port:

```powershell
streamlit run ui/streamlit_app.py --server.port 8503
```

## Direct Orchestrator Usage

```python
from orchestrator.workflow_orchestrator import WorkflowOrchestrator

orchestrator = WorkflowOrchestrator()

result = orchestrator.process_question(
    member_id="MEM001",
    date_of_birth="1985-03-15",
    question="Is the member eligible for coverage?",
)

print(result["run_id"])
print(result["intent"])
print(result["csr_ready"])
print(result["human_review_needed"])
```

## API Usage

### Process a question

```powershell
curl -X POST http://localhost:8000/question `
  -H "Content-Type: application/json" `
  -d '{
    "member_id": "MEM001",
    "date_of_birth": "1985-03-15",
    "question": "Is the member eligible?"
  }'
```

### Classify intent

```powershell
curl http://localhost:8000/intent-classifier/Is%20the%20member%20eligible
```

### Get pending human review cases

```powershell
curl http://localhost:8000/human-review-queue
```

## Supported Workflows

### Eligibility

Verifies whether a member has active coverage.

Outcomes: Active, Terminated, Member Not Found, DOB Mismatch.

### Coordination of Benefits

Determines payer order for members with multiple coverages.

Current rules include employee coverage before spouse/dependent coverage, Medicaid as payer of last resort, and active-plan filtering by date of service.

### Benefits

Determines whether a requested service is covered.

Supported categories include primary care, specialist visits, physical therapy, imaging, lab work, emergency room, preventive care, urgent care, and prescription services.

### Claims

Returns claim status, financial fields, denial reason when present, and a CSR-ready summary.

### Prior Authorization

Returns prior authorization status, service details, expiration date when present, denial reason when present, and a CSR-ready summary.

### Guardrail

Routes unsupported or unclear requests into supervisor review instead of forcing an unsafe answer.

## Persistence

The local SQLite database is created at `csr_assistant.db` during local runs. It stores:

- Assistant runs
- CSR feedback
- Human review cases
- Observability metrics

The database is intentionally ignored by git because it is local runtime state.

## Validation

Current validation commands:

```powershell
python -m pytest tests
python app.py
```

Expected test status:

```text
15 passed
```

## Notes

This project currently uses mock adapters and local SQLite persistence. It is suitable for demos, workflow validation, and portfolio review. Production use would require authentication, authorization, real data integrations, PHI handling controls, secrets management, deployment configuration, and operational monitoring.

## Version

Version: 1.0.0  
Last updated: 2026-06-11
