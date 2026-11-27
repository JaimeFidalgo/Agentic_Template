import pytest
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_xai import ChatXAI

from agentic.config import Settings
from agentic.llm import get_llm
from agentic.providers import LLMProvider


@pytest.mark.parametrize(
    ("provider", "client_type", "default_model"),
    [
        (LLMProvider.OPENAI, ChatOpenAI, "gpt-4o-mini"),
        (LLMProvider.XAI, ChatXAI, "grok-4"),
        (LLMProvider.GROQ, ChatGroq, "openai/gpt-oss-20b"),
    ],
)
def test_get_llm_uses_selected_provider(monkeypatch, provider, client_type, default_model):
    settings = Settings(
        _env_file=None,
        llm_provider=provider,
        openai_api_key="test-key" if provider == LLMProvider.OPENAI else "",
        xai_api_key="test-key" if provider == LLMProvider.XAI else "",
        groq_api_key="test-key" if provider == LLMProvider.GROQ else "",
        openai_model="",
        xai_model="",
        groq_model="",
        temperature=0.2,
    )
    monkeypatch.setattr("agentic.llm.get_settings", lambda: settings)

    llm = get_llm()

    assert isinstance(llm, client_type)
    assert llm.model_name == default_model
    assert getattr(llm, f"{provider.value}_api_key").get_secret_value() == "test-key"
    assert llm.temperature == 0.2


def test_get_llm_uses_provider_specific_model_override(monkeypatch):
    settings = Settings(
        _env_file=None,
        llm_provider=LLMProvider.GROQ,
        groq_api_key="test-key",
        groq_model="my-groq-model",
    )
    monkeypatch.setattr("agentic.llm.get_settings", lambda: settings)

    assert get_llm().model_name == "my-groq-model"


def test_get_llm_reports_missing_selected_key(monkeypatch):
    settings = Settings(_env_file=None, llm_provider=LLMProvider.XAI, xai_api_key="")
    monkeypatch.setattr("agentic.llm.get_settings", lambda: settings)

    with pytest.raises(ValueError, match="XAI_API_KEY"):
        get_llm()
