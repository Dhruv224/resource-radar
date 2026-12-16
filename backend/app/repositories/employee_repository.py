import re
from datetime import date
from typing import List, Optional

from bson import ObjectId
from bson.errors import InvalidId

from app.core.db import employees
from app.core.role_match import role_regex
from app.core.constants import DEFAULT_LIMIT, MAX_LIMIT
from app.core.exceptions import NotFoundException, ValidationException
from app.models.employee import Employee

def _parse(doc: dict) -> Employee:
    return Employee(**doc)

def _safe_limit(limit: int) -> int:
    return min(limit, MAX_LIMIT)

def get_all_employees(limit: int = DEFAULT_LIMIT) -> List[Employee]:
    """Return every employee, sorted by lowest current allocation first,
    capped at `limit` results."""
    cursor = employees.find().sort("allocation", 1).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]

def get_employee_by_id(employee_id: str) -> Employee:
    """Return a single employee by its MongoDB id.

    Raises:
        ValidationException: if `employee_id` is not a valid ObjectId.
        NotFoundException: if no employee exists with that id.
    """
    try:
        oid = ObjectId(employee_id)
    except InvalidId:
        raise ValidationException(f"Invalid employee id: {employee_id}")

    doc = employees.find_one({"_id": oid})
    if doc is None:
        raise NotFoundException(f"Employee with id {employee_id} not found")
    return _parse(doc)

def find_employee_by_id(employee_id: str) -> Optional[Employee]:
    """Like get_employee_by_id, but returns None for an unknown or malformed
    id instead of raising - for checking ids that came from an LLM."""
    try:
        return get_employee_by_id(employee_id)
    except (ValidationException, NotFoundException):
        return None

def get_employees_by_name(name: str, limit: int = DEFAULT_LIMIT) -> List[Employee]:
    """Return employees whose name matches (case-insensitive, partial match),
    sorted by lowest current allocation first, capped at `limit` results."""
    cursor = employees.find({"name": {"$regex": name, "$options": "i"}}).sort("allocation", 1).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]

def get_employees_by_role(role: str, limit: int = DEFAULT_LIMIT) -> List[Employee]:
    """Return employees with the given role (e.g. 'Backend Engineer'; 'Backend Developer' or just 'Backend' match too),
    sorted by lowest current allocation first, capped at `limit` results."""
    cursor = employees.find({"role": {"$regex": role_regex(role), "$options": "i"}}).sort("allocation", 1).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]

def get_employees_by_seniority(seniority: str, limit: int = DEFAULT_LIMIT) -> List[Employee]:
    """Return employees with the given seniority (e.g. 'Senior'),
    sorted by lowest current allocation first, capped at `limit` results."""
    cursor = employees.find({"seniority": {"$regex": f"^{seniority}$", "$options": "i"}}).sort("allocation", 1).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]

def _skill_patterns(skills: List[str]) -> list:
    """Skills are stored lowercase but the LLM often writes "React"; a plain $in is
    case-sensitive and would return nothing. Match each skill exactly, ignoring case."""
    return [re.compile(f"^{re.escape(s.strip())}$", re.IGNORECASE) for s in skills if s.strip()]

def get_employees_by_skills(
    skills: List[str],
    match_all: bool = False,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> List[Employee]:
    """Return employees who have at least one of `skills` (or all of them if
    match_all=True). Without min_availability, sorted by lowest current
    allocation first (most available). With min_availability, filtered to
    only employees with at least that much free capacity (100 - allocation),
    then sorted by highest allocation first among qualifiers - i.e. the
    tightest fit, not the most available. Capped at `limit` results."""

    operator = "$all" if match_all else "$in"
    query: dict = {"skills": {operator: _skill_patterns(skills)}}
    sort_dir = 1

    if min_availability is not None:
        query["allocation"] = {"$lte": 100 - min_availability}
        sort_dir = -1
    cursor = employees.find(query).sort("allocation", sort_dir).limit(_safe_limit(limit))

    return [_parse(doc) for doc in cursor]

def get_available_employees(
    max_allocation: int = 100,
    available_from: Optional[date] = None,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> List[Employee]:
    """Return employees whose current allocation is below `max_allocation`,
    optionally available on or before `available_from`. Without
    min_availability, sorted by lowest current allocation first (most
    available). With min_availability, additionally filtered to only
    employees with at least that much free capacity, then sorted by highest
    allocation first among qualifiers - i.e. the tightest fit. Capped at
    `limit` results."""

    query: dict = {"allocation": {"$lt": max_allocation}}
    if available_from is not None:
        query["available_from"] = {"$lte": available_from.isoformat()}
    sort_dir = 1
    if min_availability is not None:
        query["allocation"] = {"$lt": max_allocation, "$lte": 100 - min_availability}
        sort_dir = -1
        
    cursor = employees.find(query).sort("allocation", sort_dir).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]

def search_employees(
    role: Optional[str] = None,
    seniority: Optional[str] = None,
    skills: Optional[List[str]] = None,
    min_allocation: Optional[int] = None,
    max_allocation: Optional[int] = None,
    limit: int = DEFAULT_LIMIT,
    min_availability: Optional[int] = None,
) -> List[Employee]:
    """Flexible search combining role, seniority, skills, and allocation
    range filters. Without min_availability, sorted by lowest current
    allocation first (most available). With min_availability, additionally
    filtered to only employees with at least that much free capacity, then
    sorted by highest allocation first among qualifiers - i.e. the tightest
    fit. Only the filters provided are applied. Capped at `limit` results."""
    query: dict = {}
    if role:
        query["role"] = {"$regex": role_regex(role), "$options": "i"}
    if seniority:
        query["seniority"] = {"$regex": f"^{seniority}$", "$options": "i"}
    if skills:
        query["skills"] = {"$in": _skill_patterns(skills)}

    sort_dir = 1
    allocation_filter: dict = {}
    if min_allocation is not None:
        allocation_filter["$gte"] = min_allocation
    if max_allocation is not None:
        allocation_filter["$lte"] = max_allocation
    if min_availability is not None:
        allocation_filter["$lte"] = min(allocation_filter.get("$lte", 100), 100 - min_availability)
        sort_dir = -1
    if allocation_filter:
        query["allocation"] = allocation_filter

    cursor = employees.find(query).sort("allocation", sort_dir).limit(_safe_limit(limit))
    return [_parse(doc) for doc in cursor]