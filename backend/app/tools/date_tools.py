from datetime import date, timedelta

from langchain_core.tools import tool

@tool
def get_default_start_date() -> str:
    """Return a sensible default project start date (3 days from today, format
    YYYY-MM-DD) to use only when the user hasn't specified one themselves."""
    return (date.today() + timedelta(days=3)).isoformat()
