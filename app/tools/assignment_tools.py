from langchain_core.tools import tool

from app.repositories import assignment_repository
from app.tools.utils import to_json

@tool
def get_all_assignments() -> str:
    """Get a list of every assignment (which employee is on which project, and in what role)."""
    return to_json(assignment_repository.get_all_assignments())

@tool
def get_assignment_by_id(assignment_id: str) -> str:
    """Get a single assignment's full details by its MongoDB id."""
    return to_json(assignment_repository.get_assignment_by_id(assignment_id))

@tool
def get_assignments_by_project(project_id: str) -> str:
    """Get all assignments for a given project id."""
    return to_json(assignment_repository.get_assignments_by_project(project_id))

@tool
def get_assignments_by_employee(employee_id: str) -> str:
    """Get all assignments for a given employee id."""
    return to_json(assignment_repository.get_assignments_by_employee(employee_id))

@tool
def get_project_team(project_id: str) -> str:
    """Get the team assigned to a project, with each assignment enriched with
    the employee's name, role, and seniority. Use this to answer 'who is on this project' questions."""
    return to_json(assignment_repository.get_project_team(project_id))

@tool
def get_employee_projects(employee_id: str) -> str:
    """Get the projects an employee is assigned to, with each assignment enriched
    with the project's client, name, and status. Use this to answer 'what is this person working on' questions."""
    return to_json(assignment_repository.get_employee_projects(employee_id))
