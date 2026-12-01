# Tests unitarios de herramientas del agente (sección UNITARIOS): sin LLM ni red.
from datetime import datetime, timedelta

from agentic.tools.example import get_files_list, get_sum, get_time


def test_get_time_returns_utc_iso():
    result = datetime.fromisoformat(get_time.invoke({}))

    assert result.utcoffset() == timedelta(0)


def test_get_sum_adds_two_numbers():
    assert get_sum.invoke({"a": 2, "b": 3}) == 5


def test_get_sum_adds_decimal_numbers():
    assert get_sum.invoke({"a": 2, "b": 2.5}) == 4.5


def test_get_sum_returns_actionable_error_for_missing_input():
    result = get_sum.invoke({"a": 2})

    assert isinstance(result, str)
    assert "two numbers named 'a' and 'b'" in result
    assert "'b'" in result


def test_get_sum_returns_actionable_error_for_invalid_input():
    result = get_sum.invoke({"a": "not a number", "b": 3})

    assert isinstance(result, str)
    assert "two numbers named 'a' and 'b'" in result
    assert "'a'" in result


def test_get_files_list_returns_only_csv_files(tmp_path, monkeypatch):
    (tmp_path / "claims.csv").write_text("claim_id\n1\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("private note", encoding="utf-8")
    monkeypatch.setattr("agentic.tools.example.CSV_INPUT_DIR", tmp_path)

    assert get_files_list.invoke({}) == ["claims.csv"]
