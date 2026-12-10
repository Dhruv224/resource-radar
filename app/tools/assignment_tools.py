from langchain_core.tools import tool

from app.constants.constants import DEFAULT_LIMIT
from app.repositories import assignment_repository
from app.tools.utils import to_json

@tool
def get_all_assignments(limit: int = DEFAULT_LIMIT) -> str:
    """Get a list of every assignment (which employee is on which project, and
    in what role), highest allocation first. Capped at `limit` results."""
    return to_json(assignment_repository.get_all_assignments(limit=limit))

@tool
def get_assignment_by_id(assignment_id: str) -> str:
    """Get a single assignment's full details by its MongoDB id."""
    return to_json(assignment_repository.get_assignment_by_id(assignment_id))

@tool
def get_assignments_by_project(project_id: str, limit: int = DEFAULT_LIMIT) -> str:
    """Get all assignments for a given project id, highest allocation first.
    Capped at `limit` results."""
    return to_json(assignment_repository.get_assignments_by_project(project_id, limit=limit))

@tool
def get_assignments_by_employee(employee_id: str, limit: int = DEFAULT_LIMIT) -> str:
    """Get all assignments for a given employee id, highest allocation first.
    Capped at `limit` results."""
    return to_json(assignment_repository.get_assignments_by_employee(employee_id, limit=limit))

@tool
def get_project_team(project_id: str, limit: int = DEFAULT_LIMIT) -> str:
    """Get the team assigned to a project, with each assignment enriched with
    the employee's name, role, and seniority, highest allocation first. Use
    this to answer 'who is on this project' questions. Capped at `limit` results."""
    return to_json(assignment_repository.get_project_team(project_id, limit=limit))

@tool
def get_employee_projects(employee_id: str, limit: int = DEFAULT_LIMIT) -> str:
    """Get the projects an employee is assigned to, with each assignment enriched
    with the project's client, name, and status, highest allocation first. Use
    this to answer 'what is this person working on' questions. Capped at `limit` results."""
    return to_json(assignment_repository.get_employee_projects(employee_id, limit=limit))