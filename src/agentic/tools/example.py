from datetime import UTC, datetime

from langchain_core.tools import tool


@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(UTC).isoformat()

@tool
def get_sum(a: int, b: int) -> int:
    """Return the sum of two numbers."""
    return a + b
