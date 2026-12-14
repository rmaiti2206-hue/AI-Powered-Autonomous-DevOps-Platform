from app.core.config import settings
from app.models.schemas import DeployRequest

async def deploy(request: DeployRequest) -> dict:
    if not settings.automation_enabled:
        return {"status": "dry_run", "message": "Automation disabled; no cluster changes made.",
                "app_name": request.app_name, "image": request.image}
    if not settings.kubernetes_enabled:
        return {"status": "blocked", "message": "Kubernetes integration is disabled."}

    from kubernetes import client, config
    if settings.kubeconfig_path:
        config.load_kube_config(config_file=settings.kubeconfig_path)
    else:
        config.load_incluster_config()

    api = client.AppsV1Api()
    labels = {"app": request.app_name}
    container = client.V1Container(
        name=request.app_name, image=request.image,
        ports=[client.V1ContainerPort(container_port=request.container_port)]
    )
    body = client.V1Deployment(
        metadata=client.V1ObjectMeta(name=request.app_name),
        spec=client.V1DeploymentSpec(
            replicas=request.replicas,
            selector=client.V1LabelSelector(match_labels=labels),
            strategy=client.V1DeploymentStrategy(type="RollingUpdate"),
            template=client.V1PodTemplateSpec(
                metadata=client.V1ObjectMeta(labels=labels),
                spec=client.V1PodSpec(containers=[container])
            )
        )
    )
    try:
        api.create_namespaced_deployment(namespace=request.namespace, body=body)
        action = "created"
    except client.exceptions.ApiException as exc:
        if exc.status != 409:
            raise
        api.patch_namespaced_deployment(name=request.app_name, namespace=request.namespace, body=body)
        action = "updated"
    return {"status": "submitted", "action": action, "deployment": request.app_name,
            "namespace": request.namespace}
