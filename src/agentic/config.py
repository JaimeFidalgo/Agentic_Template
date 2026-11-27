from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from agentic.providers import PROVIDERS, LLMProvider

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    llm_provider: LLMProvider = LLMProvider.OPENAI
    openai_api_key: str = ""
    xai_api_key: str = ""
    groq_api_key: str = ""
    openai_model: str = ""
    xai_model: str = ""
    groq_model: str = ""
    temperature: float = 0.0
    langsmith_tracing: bool = False
    langsmith_api_key: str = ""

    @property
    def model(self) -> str:
        model = getattr(self, f"{self.llm_provider.value}_model")
        return model or PROVIDERS[self.llm_provider].default_model

    @property
    def api_key(self) -> str:
        return getattr(self, f"{self.llm_provider.value}_api_key")

    @property
    def api_key_var(self) -> str:
        return f"{self.llm_provider.value.upper()}_API_KEY"

    @property
    def model_var(self) -> str:
        return f"{self.llm_provider.value.upper()}_MODEL"


@lru_cache
def get_settings() -> Settings:
    return Settings()
