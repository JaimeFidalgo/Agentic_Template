# Pruebas con el LLM real (marker: integration, sección CONECTIVIDAD del informe): validan clave, modelo y red,
# y que el agente usa la herramienta get_time. Consumen API: se excluyen por defecto (pytest -m integration).
import pytest
from langchain_core.messages import ToolMessage

pytestmark = pytest.mark.integration


def test_llm_responds():
    from agentic.llm import get_llm

    response = get_llm().invoke("Responde solo: OK").content
    assert isinstance(response, str) and "ok" in response.casefold()


def test_agent_uses_time_tool():
    from agentic.graphs.react import build_graph

    result = build_graph().invoke(
        {"messages": [("user", "¿Qué hora es ahora en UTC?")]},
        {"configurable": {"thread_id": "test-connectivity"}},
    )
    assert any(
        isinstance(message, ToolMessage) and message.name == "get_time"
        for message in result["messages"]
    )
