from prometheus_client import Counter
from app.core.config import settings
from app.models.schemas import PipelineEvent
from app.services.ai_analyzer import analyze_logs
from app.providers.github import rerun_github_workflow
from app.providers.jenkins import rerun_jenkins_job

PIPELINE_EVENTS = Counter("pipeline_events_total", "Pipeline events", ["status", "stage"])
PIPELINE_RETRIES = Counter("pipeline_retry_requests_total", "Pipeline retry requests", ["provider"])

async def process_pipeline_event(event: PipelineEvent) -> dict:
    PIPELINE_EVENTS.labels(status=event.status, stage=event.stage).inc()
    result = {"pipeline_id": event.pipeline_id, "status": event.status, "action": "none"}
    if event.status == "success":
        return result

    result["analysis"] = await analyze_logs(event.logs or f"Failure at {event.stage}")
    if not (event.retryable and settings.automation_enabled):
        result["action"] = "manual_review"
        return result

    if event.provider == "github" and event.run_id:
        retry_result = await rerun_github_workflow(event.repository, event.run_id)
    elif event.provider == "jenkins" and event.job_url:
        retry_result = await rerun_jenkins_job(event.job_url)
    else:
        retry_result = {"status": "not_configured",
                        "message": "Provide provider metadata and configure the provider credentials."}

    result["retry"] = retry_result
    result["action"] = "retry_requested" if retry_result.get("status") == "requested" else "manual_review"
    if result["action"] == "retry_requested":
        PIPELINE_RETRIES.labels(provider=event.provider).inc()
    return result
