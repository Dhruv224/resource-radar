from typing import List, Optional

from bson import ObjectId
from bson.errors import InvalidId

from app.config.db import projects
from app.exceptions import NotFoundException, ValidationException
from app.models.project import Project

def _parse(doc: dict) -> Project:
    return Project(**doc)

def get_all_projects() -> List[Project]:
    """Return every project."""
    return [_parse(doc) for doc in projects.find()]

def get_project_by_id(project_id: str) -> Project:
    """Return a single project by its MongoDB id.

    Raises:
        ValidationException: if `project_id` is not a valid ObjectId.
        NotFoundException: if no project exists with that id.
    """
    try:
        oid = ObjectId(project_id)
    except InvalidId:
        raise ValidationException(f"Invalid project id: {project_id}")

    doc = projects.find_one({"_id": oid})
    if doc is None:
        raise NotFoundException(f"Project with id {project_id} not found")
    return _parse(doc)

def get_projects_by_name(name: str) -> List[Project]:
    """Return projects whose name matches (case-insensitive, partial match)."""
    cursor = projects.find({"name": {"$regex": name, "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def get_projects_by_client(client: str) -> List[Project]:
    """Return projects for the given client (case-insensitive, partial match)."""
    cursor = projects.find({"client": {"$regex": client, "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def get_projects_by_status(status: str) -> List[Project]:
    """Return projects with the given status (e.g. 'active', 'completed')."""
    cursor = projects.find({"status": {"$regex": f"^{status}$", "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def search_projects(
    client: Optional[str] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = None,
) -> List[Project]:
    """Flexible search combining client, status, and a keyword matched against
    the project name or requirement text."""
    query: dict = {}
    if client:
        query["client"] = {"$regex": client, "$options": "i"}
    if status:
        query["status"] = {"$regex": f"^{status}$", "$options": "i"}
    if keyword:
        query["$or"] = [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"requirement": {"$regex": keyword, "$options": "i"}},
        ]

    cursor = projects.find(query)
    return [_parse(doc) for doc in cursor]
