from datetime import date
from typing import List, Optional

from langchain_core.tools import tool

from app.constants.constants import DEFAULT_LIMIT
from app.repositories import employee_repository
from app.tools.utils import to_json

@tool
def get_all_employees(limit: int = DEFAULT_LIMIT) -> str:
    """Get a list of every employee with their role, seniority, skills, allocation,
    and availability, sorted by lowest current allocation first. Capped at `limit`
    results (default 20, max 50)."""
    return to_json(employee_repository.get_all_employees(limit=limit))

@tool
def get_employee_by_id(employee_id: str) -> str:
    """Get a single employee's full details by their MongoDB id."""
    return to_json(employee_repository.get_employee_by_id(employee_id))

@tool
def get_employees_by_name(name: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find employees whose name matches the given text (partial, case-insensitive),
    sorted by lowest current allocation first. Capped at `limit` results."""
    return to_json(employee_repository.get_employees_by_name(name, limit=limit))

@tool
def get_employees_by_role(role: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find employees with a given role, e.g. 'Backend Engineer', sorted by
    lowest current allocation first. Capped at `limit` results."""
    return to_json(employee_repository.get_employees_by_role(role, limit=limit))

@tool
def get_employees_by_seniority(seniority: str, limit: int = DEFAULT_LIMIT) -> str:
    """Find employees with a given seniority level, e.g. 'Senior', 'Mid', 'Junior',
    sorted by lowest current allocation first. Capped at `limit` results."""
    return to_json(employee_repository.get_employees_by_seniority(seniority, limit=limit))

@tool
def get_employees_by_skills(
    skills: List[str],
    match_all: bool = False,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> str:
    """Find employees who have at least one of the given skills (set match_all=True
    to require every skill listed). Without min_availability: sorted by lowest
    current allocation first (most available). With min_availability: only
    employees with at least that much free capacity (0-100) are returned, sorted
    by tightest fit first (least excess free capacity) - always pass this when the
    role has a specific availability requirement, instead of filtering an unsorted
    list yourself. Capped at `limit` results (default 20, max 50)."""
    return to_json(
        employee_repository.get_employees_by_skills(
            skills, match_all=match_all, limit=limit, min_availability=min_availability
        )
    )

@tool
def get_available_employees(
    max_allocation: int = 100,
    available_from: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> str:
    """Find employees whose current allocation is below max_allocation (0-100),
    optionally available on or before a given date (format: YYYY-MM-DD). Without
    min_availability: sorted by lowest current allocation first (most available).
    With min_availability: only employees with at least that much free capacity
    are returned, sorted by tightest fit first (least excess free capacity) -
    always pass this when the role has a specific availability requirement.
    Capped at `limit` results (default 20, max 50)."""
    parsed_date = date.fromisoformat(available_from) if available_from else None
    return to_json(
        employee_repository.get_available_employees(
            max_allocation=max_allocation, available_from=parsed_date, limit=limit, min_availability=min_availability
        )
    )

@tool
def search_employees(
    role: Optional[str] = None,
    seniority: Optional[str] = None,
    skills: Optional[List[str]] = None,
    min_allocation: Optional[int] = None,
    max_allocation: Optional[int] = None,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> str:
    """Flexible employee search combining role, seniority, skills, and allocation
    range filters. Without min_availability: sorted by lowest current allocation
    first (most available). With min_availability: only employees with at least
    that much free capacity are returned, sorted by tightest fit first (least
    excess free capacity) - always pass this when the role has a specific
    availability requirement, instead of filtering an unsorted list yourself.
    Only the filters provided are applied. Capped at `limit` results (default 20, max 50)."""
    return to_json(
        employee_repository.search_employees(
            role=role, seniority=seniority, skills=skills,
            min_allocation=min_allocation, max_allocation=max_allocation, limit=limit,
            min_availability=min_availability,
        )
    )
