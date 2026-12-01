from datetime import UTC, datetime
from pathlib import Path

from langchain_core.tools import StructuredTool, tool
from pydantic import ValidationError

CSV_INPUT_DIR = Path(__file__).resolve().parents[3] / "data" / "inbox"


def _get_sum_validation_error(error: ValidationError) -> str:
    return (
        "Invalid input for get_sum. Provide two numbers named 'a' and 'b'. "
        f"Details: {error}"
    )


@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    return datetime.now(UTC).isoformat()


def _sum(a: float, b: float) -> float:
    """Return the sum of two numbers; explain invalid input so it can be corrected."""
    return a + b


get_sum = StructuredTool.from_function(
    func=_sum,
    name="get_sum",
    handle_validation_error=_get_sum_validation_error,
)


@tool
def get_files_list() -> list[str]:
    """List CSV files available in the project's shared input folder."""
    return sorted(
        path.name
        for path in CSV_INPUT_DIR.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"
    )
