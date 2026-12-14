import httpx
from app.core.config import settings

async def rerun_jenkins_job(job_url: str) -> dict:
    """Trigger a Jenkins job build. Supply a trusted, preconfigured job URL only."""
    if not settings.jenkins_user or not settings.jenkins_api_token:
        return {"status": "not_configured", "message": "Jenkins credentials are not configured."}
    if not job_url.startswith(settings.jenkins_base_url.rstrip("/") + "/"):
        return {"status": "blocked", "message": "Job URL is outside the configured Jenkins base URL."}
    async with httpx.AsyncClient(auth=(settings.jenkins_user, settings.jenkins_api_token),
                                 timeout=20) as client:
        response = await client.post(job_url.rstrip("/") + "/build")
    if response.status_code not in (200, 201, 202):
        return {"status": "error", "http_status": response.status_code,
                "message": response.text[:1000]}
    return {"status": "requested", "provider": "jenkins"}
