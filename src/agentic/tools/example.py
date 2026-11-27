from datetime import UTC, datetime

from langchain_core.tools import tool


@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(UTC).isoformat()
