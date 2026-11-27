# Pruebas con el LLM real (marker: integration, sección CONECTIVIDAD del informe): validan clave, modelo y red,
# y que el agente usa la herramienta get_time. Consumen API: se excluyen por defecto (pytest -m integration).
import pytest

pytestmark = pytest.mark.integration


def test_llm_responds():
    from agentic.llm import get_llm

    assert get_llm().invoke("Responde solo: OK").content.strip()


def test_agent_uses_time_tool():
    from agentic.graphs.react import build_graph

    result = build_graph().invoke(
        {"messages": [("user", "¿Qué hora es ahora en UTC? Usa la herramienta.")]},
        {"configurable": {"thread_id": "test-connectivity"}},
    )
    assert any(getattr(m, "name", None) == "get_time" for m in result["messages"])
