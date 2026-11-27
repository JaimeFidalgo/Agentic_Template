from datetime import datetime, timezone

from langchain_core.tools import tool


@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(timezone.utc).isoformat()
