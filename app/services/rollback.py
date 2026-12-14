import subprocess
from app.core.config import settings
from app.models.schemas import RollbackRequest

async def rollback(request: RollbackRequest) -> dict:
    if not settings.automation_enabled:
        return {"status": "blocked", "message": "Automation is disabled."}
    if not settings.kubernetes_enabled:
        return {"status": "blocked", "message": "Kubernetes integration is disabled."}

    command = ["kubectl", "rollout", "undo", f"deployment/{request.deployment}",
               "--namespace", request.namespace]
    if settings.kubeconfig_path:
        command.extend(["--kubeconfig", settings.kubeconfig_path])
    try:
        completed = subprocess.run(command, check=True, capture_output=True, text=True, timeout=60)
        return {"status": "rollback_submitted", "deployment": request.deployment,
                "namespace": request.namespace, "output": completed.stdout.strip()}
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return {"status": "rollback_failed", "deployment": request.deployment,
                "error": str(exc)}
