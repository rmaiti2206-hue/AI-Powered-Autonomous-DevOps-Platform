from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Autonomous DevOps Platform"
    environment: str = "development"
    log_level: str = "INFO"
    automation_enabled: bool = False
    max_pipeline_retries: int = 2
    retry_base_delay_seconds: int = 2
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    kubernetes_enabled: bool = False
    kubeconfig_path: str = ""
    k8s_namespace: str = "default"
    webhook_secret: str = "change-me"
    github_token: str = ""
    jenkins_base_url: str = ""
    jenkins_user: str = ""
    jenkins_api_token: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
