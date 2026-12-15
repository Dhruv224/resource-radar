"""The single place that decides whether an employee can fill a role.

Pure function, no database or LLM: callers load the Employee first. Used by
the candidate search (to reject bad LLM picks), by revisions (to re-check
people after a role changes, or a reviewer names someone), and by the team
builder (to catch anyone whose capacity changed between rounds)."""

from typing import Optional

from app.models.employee import Employee
from app.schemas.llm_output import RoleRequirement

def free_capacity(employee: Employee) -> int:
    return 100 - employee.allocation

def check_candidate(role: RoleRequirement, employee: Employee, allocation: int) -> Optional[str]:
    """Returns why `employee` can't take `role` at `allocation`%, or None if they can."""

    free = free_capacity(employee)
    name = employee.name

    if allocation <= 0:
        return f"{name}: has no free capacity (already {employee.allocation}% allocated)"

    if allocation > free:
        return (
            f"{name}: requested {allocation}% allocation exceeds "
            f"{free}% free capacity (already {employee.allocation}% allocated elsewhere)"
        )

    if role.availability is not None and free < role.availability:
        return f"{name}: only {free}% free capacity, below the required {role.availability}%"

    if role.skills:
        required = {s.lower() for s in role.skills}
        if not required & {s.lower() for s in employee.skills}:
            return f"{name}: missing required skill(s) {role.skills}"
    elif role.title.lower() not in employee.role.lower() and employee.role.lower() not in role.title.lower():
        return f"{name}: actual role '{employee.role}' does not match requested '{role.title}'"

    return None

def allocation_for(role: RoleRequirement, employee: Employee) -> int:
    """The allocation to give someone assigned directly (not via search): the
    role's required % if it has one, otherwise all their free capacity."""

    return role.availability if role.availability is not None else free_capacity(employee)
