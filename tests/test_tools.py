# Tests unitarios de herramientas del agente (sección UNITARIOS): sin LLM ni red.
from datetime import datetime, timedelta

from agentic.tools.example import get_sum, get_time


def test_get_time_returns_utc_iso():
    result = datetime.fromisoformat(get_time.invoke({}))

    assert result.utcoffset() == timedelta(0)


def test_get_sum_adds_two_numbers():
    assert get_sum.invoke({"a": 2, "b": 3}) == 5
