from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from langchain_core.language_models import BaseChatModel
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_xai import ChatXAI


class LLMProvider(StrEnum):
    OPENAI = "openai"
    XAI = "xai"
    GROQ = "groq"


@dataclass(frozen=True)
class ProviderConfig:
    default_model: str
    client: Callable[..., BaseChatModel]


PROVIDERS: dict[LLMProvider, ProviderConfig] = {
    LLMProvider.OPENAI: ProviderConfig("gpt-4o-mini", ChatOpenAI),
    LLMProvider.XAI: ProviderConfig("grok-4", ChatXAI),
    LLMProvider.GROQ: ProviderConfig("openai/gpt-oss-20b", ChatGroq),
}
