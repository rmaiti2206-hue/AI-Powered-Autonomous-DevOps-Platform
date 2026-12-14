import httpx
from app.core.config import settings

async def rerun_github_workflow(repository: str, run_id: str) -> dict:
    """Request a GitHub Actions workflow rerun. Requires repo-scoped Actions permissions."""
    if not settings.github_token:
        return {"status": "not_configured", "message": "GITHUB_TOKEN is not configured."}
    url = f"https://api.github.com/repos/{repository}/actions/runs/{run_id}/rerun"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {settings.github_token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(url, headers=headers)
    if response.status_code not in (201, 202):
        return {"status": "error", "http_status": response.status_code,
                "message": response.text[:1000]}
    return {"status": "requested", "provider": "github", "run_id": run_id}
