from langchain_core.language_models import BaseChatModel

from agentic.config import get_settings
from agentic.providers import PROVIDERS


def get_llm() -> BaseChatModel:
    s = get_settings()
    if not s.api_key.strip():
        raise ValueError(f"{s.api_key_var} is required when LLM_PROVIDER={s.llm_provider}")
    return PROVIDERS[s.llm_provider].client(
        model=s.model,
        temperature=s.temperature,
        api_key=s.api_key,
    )
