# Project structure and responsibilities

```text
ai-autonomous-devops-platform/
├── .github/workflows/ci.yml        # GitHub Actions CI and event callback
├── app/
│   ├── core/config.py              # Environment-based configuration
│   ├── models/schemas.py           # Validated API request models
│   ├── providers/
│   │   ├── github.py               # GitHub Actions workflow rerun API
│   │   └── jenkins.py              # Jenkins build trigger API
│   ├── services/
│   │   ├── ai_analyzer.py          # OpenAI analysis + local heuristic fallback
│   │   ├── deployment.py           # Kubernetes Deployment create/update
│   │   ├── pipeline_orchestrator.py# Failure triage and provider retry dispatch
│   │   ├── retry_manager.py        # Bounded exponential-backoff utility
│   │   └── rollback.py             # Kubernetes rollout undo
│   └── main.py                     # FastAPI routes and metrics
├── docs/PROJECT_STRUCTURE.md       # This guide
├── k8s/                            # Namespace, API Deployment and Service
├── monitoring/prometheus.yml       # Prometheus scrape target
├── terraform/                      # AWS provider and infrastructure variables scaffold
├── tests/                          # API and log analyzer tests
├── Dockerfile                      # API container image
├── docker-compose.yml              # API + Prometheus local stack
├── Jenkinsfile                     # Jenkins pipeline and callback
├── requirements.txt                # Python dependencies
├── pyproject.toml                  # Pytest/Ruff settings
├── .env.example                    # Configuration template
├── .gitignore
└── README.md
```

## End-to-end flow
1. CI pipeline checks out code, runs tests, and builds the container.
2. CI sends a pipeline result to the FastAPI webhook.
3. A failed run is analyzed by OpenAI or local heuristic matching.
4. When explicitly enabled, the orchestrator asks GitHub Actions or Jenkins to rerun the job.
5. A deployment request applies a Kubernetes Deployment.
6. A rollback request invokes Kubernetes rollout undo.
7. Prometheus scrapes event and retry metrics.

The retry manager is a reusable bounded exponential-backoff helper. CI reruns are delegated to provider APIs because those jobs execute on GitHub/Jenkins, not inside the API process.
