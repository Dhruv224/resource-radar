from datetime import date
from typing import List, Optional

from bson import ObjectId
from bson.errors import InvalidId

from app.config.db import employees
from app.exceptions import NotFoundException, ValidationException
from app.models.employee import Employee

def _parse(doc: dict) -> Employee:
    return Employee(**doc)

def get_all_employees() -> List[Employee]:
    """Return every employee."""
    return [_parse(doc) for doc in employees.find()]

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

def get_employees_by_name(name: str) -> List[Employee]:
    """Return employees whose name matches (case-insensitive, partial match)."""
    cursor = employees.find({"name": {"$regex": name, "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def get_employees_by_role(role: str) -> List[Employee]:
    """Return employees with the given role (e.g. 'Backend Engineer')."""
    cursor = employees.find({"role": {"$regex": f"^{role}$", "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def get_employees_by_seniority(seniority: str) -> List[Employee]:
    """Return employees with the given seniority (e.g. 'Senior')."""
    cursor = employees.find({"seniority": {"$regex": f"^{seniority}$", "$options": "i"}})
    return [_parse(doc) for doc in cursor]

def get_employees_by_skills(skills: List[str], match_all: bool = False) -> List[Employee]:
    """Return employees who have at least one of `skills` (or all of them if match_all=True)."""
    operator = "$all" if match_all else "$in"
    cursor = employees.find({"skills": {operator: skills}})
    return [_parse(doc) for doc in cursor]

def get_available_employees(max_allocation: int = 100, available_from: Optional[date] = None) -> List[Employee]:
    """Return employees whose current allocation is below `max_allocation`,
    optionally available on or before `available_from`."""
    query: dict = {"allocation": {"$lt": max_allocation}}
    if available_from is not None:
        query["available_from"] = {"$lte": available_from.isoformat()}
    cursor = employees.find(query)
    return [_parse(doc) for doc in cursor]

def search_employees(
    role: Optional[str] = None,
    seniority: Optional[str] = None,
    skills: Optional[List[str]] = None,
    min_allocation: Optional[int] = None,
    max_allocation: Optional[int] = None,
) -> List[Employee]:
    """Flexible search combining any of the given filters."""
    query: dict = {}
    if role:
        query["role"] = {"$regex": f"^{role}$", "$options": "i"}
    if seniority:
        query["seniority"] = {"$regex": f"^{seniority}$", "$options": "i"}
    if skills:
        query["skills"] = {"$in": skills}
    if min_allocation is not None or max_allocation is not None:
        allocation_filter: dict = {}
        if min_allocation is not None:
            allocation_filter["$gte"] = min_allocation
        if max_allocation is not None:
            allocation_filter["$lte"] = max_allocation
        query["allocation"] = allocation_filter

    cursor = employees.find(query)
    return [_parse(doc) for doc in cursor]
