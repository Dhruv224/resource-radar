from typing import Optional

from langchain_core.tools import tool

from app.repositories import project_repository
from app.tools.utils import to_json


@tool
def get_all_projects() -> str:
    """Get a list of every project with its client, requirement, start date, and status."""
    return to_json(project_repository.get_all_projects())


@tool
def get_project_by_id(project_id: str) -> str:
    """Get a single project's full details by its MongoDB id."""
    return to_json(project_repository.get_project_by_id(project_id))


@tool
def get_projects_by_name(name: str) -> str:
    """Find projects whose name matches the given text (partial, case-insensitive)."""
    return to_json(project_repository.get_projects_by_name(name))


@tool
def get_projects_by_client(client: str) -> str:
    """Find projects for a given client (partial, case-insensitive)."""
    return to_json(project_repository.get_projects_by_client(client))


@tool
def get_projects_by_status(status: str) -> str:
    """Find projects with a given status, e.g. 'active' or 'completed'."""
    return to_json(project_repository.get_projects_by_status(status))


@tool
def search_projects(
    client: Optional[str] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = None,
) -> str:
    """Flexible project search combining client, status, and a keyword matched
    against the project name or requirement text. Only the filters provided are applied."""
    return to_json(project_repository.search_projects(client=client, status=status, keyword=keyword))
