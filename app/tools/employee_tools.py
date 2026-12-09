from datetime import date
from typing import List, Optional

from langchain_core.tools import tool

from app.repositories import employee_repository
from app.tools.utils import to_json


@tool
def get_all_employees() -> str:
    """Get a list of every employee with their role, seniority, skills, allocation, and availability."""
    return to_json(employee_repository.get_all_employees())


@tool
def get_employee_by_id(employee_id: str) -> str:
    """Get a single employee's full details by their MongoDB id."""
    return to_json(employee_repository.get_employee_by_id(employee_id))


@tool
def get_employees_by_name(name: str) -> str:
    """Find employees whose name matches the given text (partial, case-insensitive)."""
    return to_json(employee_repository.get_employees_by_name(name))


@tool
def get_employees_by_role(role: str) -> str:
    """Find employees with a given role, e.g. 'Backend Engineer'."""
    return to_json(employee_repository.get_employees_by_role(role))


@tool
def get_employees_by_seniority(seniority: str) -> str:
    """Find employees with a given seniority level, e.g. 'Senior', 'Mid', 'Junior'."""
    return to_json(employee_repository.get_employees_by_seniority(seniority))


@tool
def get_employees_by_skills(skills: List[str], match_all: bool = False) -> str:
    """Find employees who have at least one of the given skills.
    Set match_all=True to require every skill listed instead of just one."""
    return to_json(employee_repository.get_employees_by_skills(skills, match_all=match_all))


@tool
def get_available_employees(max_allocation: int = 100, available_from: Optional[str] = None) -> str:
    """Find employees whose current allocation is below max_allocation (0-100),
    optionally available on or before a given date (format: YYYY-MM-DD)."""
    parsed_date = date.fromisoformat(available_from) if available_from else None
    return to_json(
        employee_repository.get_available_employees(max_allocation=max_allocation, available_from=parsed_date)
    )


@tool
def search_employees(
    role: Optional[str] = None,
    seniority: Optional[str] = None,
    skills: Optional[List[str]] = None,
    min_allocation: Optional[int] = None,
    max_allocation: Optional[int] = None,
) -> str:
    """Flexible employee search combining role, seniority, skills, and allocation
    range filters. Only the filters provided are applied."""
    return to_json(
        employee_repository.search_employees(
            role=role,
            seniority=seniority,
            skills=skills,
            min_allocation=min_allocation,
            max_allocation=max_allocation,
        )
    )
