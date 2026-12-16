from typing import Optional

from fastapi import APIRouter, Query

from app.core.constants import DEFAULT_LIMIT, MAX_LIMIT
from app.models.employee import Employee
from app.repositories import assignment_repository, employee_repository
from app.schemas.api import EmployeeDetailResponse

router = APIRouter(prefix="/employees", tags=["employees"])

@router.get("", response_model=list[Employee], summary="List employees, optionally filtered")
def list_employees(
    role: Optional[str] = None,
    seniority: Optional[str] = None,
    skill: Optional[list[str]] = Query(default=None, description="Repeat to match any of several skills."),
    min_availability: Optional[int] = Query(default=None, ge=0, le=100, description="Minimum free capacity, in percent."),
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
) -> list[Employee]:
    return employee_repository.search_employees(
        role=role, seniority=seniority, skills=skill, min_availability=min_availability, limit=limit
    )

@router.get("/{employee_id}", response_model=EmployeeDetailResponse, summary="Get an employee and their current projects")
def get_employee(employee_id: str) -> EmployeeDetailResponse:
    employee = employee_repository.get_employee_by_id(employee_id)
    projects = assignment_repository.get_employee_projects(employee_id)
    return EmployeeDetailResponse(employee=employee, projects=projects)
