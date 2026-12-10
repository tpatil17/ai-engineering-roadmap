from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ROADMAP_", env_file=".env", extra="ignore"
    )
    openai_api_key: SecretStr | None = Field(
        default=None, validation_alias="OPENAI_API_KEY"
    )
    llm_model: str = Field(default="gpt-4o-mini", min_length=1)
    llm_timeout_s: float = Field(default=10, gt=0)
    max_concurrency: int = Field(default=10, ge=1, le=100)
    retry_attempts: int = Field(default=3, ge=1)
    retry_base_s: float = Field(default=0.5, gt=0)
