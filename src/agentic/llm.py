from langchain_core.language_models import BaseChatModel

from agentic.config import get_settings


def get_llm() -> BaseChatModel:
    s = get_settings()
    if s.llm_provider == "xai":
        from langchain_xai import ChatXAI

        return ChatXAI(model=s.model, temperature=s.temperature, api_key=s.api_key)
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=s.model, temperature=s.temperature, api_key=s.api_key)
