from typing import Literal
from pydantic import BaseModel, Field

class AnalyzeRequest(BaseModel):
    logs: str = Field(min_length=1, max_length=100_000)

class PipelineEvent(BaseModel):
    pipeline_id: str = Field(min_length=1, max_length=200)
    repository: str = Field(min_length=1, max_length=300)
    status: Literal["success", "failed"]
    stage: str = Field(default="unknown", max_length=100)
    logs: str = Field(default="", max_length=100_000)
    retryable: bool = True
    provider: Literal["github", "jenkins", "manual"] = "manual"
    run_id: str | None = None
    job_url: str | None = None
    commit_sha: str | None = None

class DeployRequest(BaseModel):
    app_name: str = Field(pattern=r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63)
    image: str = Field(min_length=3, max_length=500)
    namespace: str = "default"
    replicas: int = Field(default=2, ge=1, le=20)
    container_port: int = Field(default=8080, ge=1, le=65535)
    environment: Literal["dev", "staging", "production"] = "dev"

class RollbackRequest(BaseModel):
    deployment: str
    namespace: str = "default"
