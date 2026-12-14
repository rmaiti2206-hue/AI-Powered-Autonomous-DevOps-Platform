# AI-Powered Autonomous DevOps Platform

A FastAPI-based DevOps automation control plane with AI-assisted CI/CD failure analysis, bounded retry decisions, Kubernetes deployment and rollout rollback hooks, and Prometheus metrics.

## Features
- Receive GitHub Actions/Jenkins pipeline event webhooks.
- Analyze logs with OpenAI when configured, otherwise use local error-signature detection.
- Request a GitHub Actions rerun or Jenkins build when automation and provider credentials are enabled.
- Deploy an application as a Kubernetes Deployment.
- Request `kubectl rollout undo` for a Deployment.
- Export Prometheus metrics.
- Run locally or with Docker Compose.

## Setup
Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs`, `http://localhost:8000/health`, and `http://localhost:8000/metrics`.

Docker:
```bash
docker compose up --build
```

## Test
```bash
pytest
```

## Pipeline webhook example
Send `POST /api/v1/events/pipeline` with header `X-Webhook-Secret` matching `WEBHOOK_SECRET`:

```json
{
  "pipeline_id": "build-123",
  "repository": "owner/repository",
  "status": "failed",
  "stage": "test",
  "logs": "ModuleNotFoundError: requests",
  "retryable": true,
  "provider": "github",
  "run_id": "123456789"
}
```

For Jenkins, set `provider` to `jenkins` and pass `job_url`. Provider reruns require `AUTOMATION_ENABLED=true` and credentials. GitHub token needs permission to rerun Actions workflows. Jenkins credentials need permission to build the target job.

## Deploy / rollback
Both require `AUTOMATION_ENABLED=true` and `KUBERNETES_ENABLED=true`, plus valid Kubernetes credentials/RBAC. Deploy accepts an image reference and creates or updates a Deployment. Rollback calls `kubectl rollout undo`; install `kubectl` in the API runtime and grant only the required permissions.

## Safety
Keep automation disabled during initial setup. Test in a disposable development cluster first. Add production approval gates, audit logging, policy enforcement, secret management, image scanning, and network restrictions. Redact secrets before sending logs to an LLM. Never expose the API publicly without TLS and webhook authentication. AWS EKS and related resources may incur charges.
