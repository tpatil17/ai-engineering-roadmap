from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix='ROADMAP_')
   
    llm_model: str = Field(default='Temp-LLM', min_length=1)
    llm_timeout_s: float = Field(default=10, ge=1)
    max_concurrency: int = Field(default=10, ge=1, le=100)
