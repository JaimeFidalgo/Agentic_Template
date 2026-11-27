from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
DEFAULT_MODELS = {"openai": "gpt-4o-mini", "xai": "grok-4"}
API_KEY_VARS = {"openai": "OPENAI_API_KEY", "xai": "XAI_API_KEY"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    llm_provider: Literal["openai", "xai"] = "openai"
    openai_api_key: str = ""
    xai_api_key: str = ""
    model_name: str = ""
    temperature: float = 0.0
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""

    @property
    def model(self) -> str:
        return self.model_name or DEFAULT_MODELS[self.llm_provider]

    @property
    def api_key(self) -> str:
        return getattr(self, f"{self.llm_provider}_api_key")

    @property
    def api_key_var(self) -> str:
        return API_KEY_VARS[self.llm_provider]


@lru_cache
def get_settings() -> Settings:
    return Settings()
