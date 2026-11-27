# Tests unitarios de las herramientas del agente (sección TOOLS del informe): se ejecutan de forma aislada, sin LLM ni red.
from agentic.tools.example import get_time


def test_get_time_returns_iso():
    assert "T" in get_time.invoke({})
