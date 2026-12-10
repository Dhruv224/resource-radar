from typing import Optional

from langchain_core.tools import tool

from app.constants.constants import DEFAULT_LIMIT
from app.repositories import project_repository
from app.tools.utils import to_json

@tool
def get_all_projects(limit: int = DEFAULT_LIMIT) -> str:
    """Get a list of every project with its client, requirement, start date, and
    status, newest first. Capped at `limit` results (default 20, max 50)."""
    return to_json(project_repository.get_all_projects(limit=limit))

@tool
def get_project_by_id(project_id: str) -> str:
    """Get a single project's full details by its MongoDB id."""
    return to_json(project_repository.get_project_by_id(project_id))

@tool
def get_projects_by_name(name: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find projects whose name matches the given text (partial, case-insensitive),
    newest first. Capped at `limit` results."""
    return to_json(project_repository.get_projects_by_name(name, limit=limit))

@tool
def get_projects_by_client(client: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find projects for a given client (partial, case-insensitive), newest
    first. Capped at `limit` results."""
    return to_json(project_repository.get_projects_by_client(client, limit=limit))

@tool
def get_projects_by_status(status: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find projects with a given status, e.g. 'active' or 'completed', newest
    first. Capped at `limit` results."""
    return to_json(project_repository.get_projects_by_status(status, limit=limit))

@tool
def search_projects(
    client: Optional[str] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
) -> str:
    """Flexible project search combining client, status, and a keyword matched
    against the project name or requirement text, newest first. Only the
    filters provided are applied. Capped at `limit` results."""
    return to_json(project_repository.search_projects(client=client, status=status, keyword=keyword, limit=limit))