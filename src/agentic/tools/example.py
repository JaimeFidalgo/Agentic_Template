from datetime import UTC, datetime
from pathlib import Path

from langchain_core.tools import tool

CSV_INPUT_DIR = Path(__file__).resolve().parents[3] / "data" / "inbox"


@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(UTC).isoformat()

@tool
def get_sum(a: int, b: int) -> int:
    """Return the sum of two numbers."""
    return a + b


@tool
def get_files_list() -> list[str]:
    """List CSV files available in the project's shared input folder."""
    return sorted(
        path.name
        for path in CSV_INPUT_DIR.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"
    )
