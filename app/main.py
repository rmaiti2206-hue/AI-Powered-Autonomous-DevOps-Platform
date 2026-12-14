from fastapi import FastAPI, Header, HTTPException
from prometheus_client import make_asgi_app
from app.core.config import settings
from app.models.schemas import AnalyzeRequest, PipelineEvent, DeployRequest, RollbackRequest
from app.services.ai_analyzer import analyze_logs
from app.services.pipeline_orchestrator import process_pipeline_event
from app.services.deployment import deploy
from app.services.rollback import rollback

app = FastAPI(title=settings.app_name, version="1.0.0")
app.mount("/metrics", make_asgi_app())

@app.get("/")
def root():
    return {"name": settings.app_name, "docs": "/docs", "health": "/health"}

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.environment}

@app.post("/api/v1/analyze")
async def analyze(request: AnalyzeRequest):
    return await analyze_logs(request.logs)

@app.post("/api/v1/events/pipeline")
async def pipeline_event(event: PipelineEvent, x_webhook_secret: str | None = Header(default=None)):
    if settings.webhook_secret and x_webhook_secret != settings.webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    return await process_pipeline_event(event)

@app.post("/api/v1/deploy")
async def deploy_app(request: DeployRequest):
    try:
        return await deploy(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Deployment request failed: {type(exc).__name__}")

@app.post("/api/v1/rollback")
async def rollback_app(request: RollbackRequest):
    try:
        result = await rollback(request)
        if result["status"] == "blocked":
            raise HTTPException(status_code=403, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Rollback request failed: {type(exc).__name__}")
