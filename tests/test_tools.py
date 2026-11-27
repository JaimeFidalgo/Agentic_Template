# Tests unitarios de las herramientas del agente (sección TOOLS del informe): se ejecutan de forma aislada, sin LLM ni red.
from datetime import datetime, timedelta

from agentic.tools.example import get_time


def test_get_time_returns_utc_iso():
    result = datetime.fromisoformat(get_time.invoke({}))

    assert result.utcoffset() == timedelta(0)
