import logging
import re
from dataclasses import dataclass, field

from app.graph.project.candidate_check import allocation_for, check_candidate
from app.models.employee import Employee
from app.repositories import employee_repository
from app.schemas.llm_output import (
    FeedbackOp,
    RoleRequirement,
    RoleResult,
    RoleUpdate,
    SuggestedAssignment,
)

logger = logging.getLogger(__name__)

class NeedsClarification(Exception):
    """The message is the question to put to the reviewer."""

@dataclass
class PlanDraft:
    roles: dict[str, RoleRequirement]
    results: dict[str, RoleResult]
    excluded_ids: list[str]
    roles_to_search: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def holders(self, role_id: str) -> list[SuggestedAssignment]:
        result = self.results.get(role_id)
        return list(result.assignments) if result else []

    def set_holders(self, role_id: str, assignments: list[SuggestedAssignment]) -> None:
        self.results[role_id] = RoleResult(assignments=assignments)

    def search(self, role_id: str) -> None:
        if role_id not in self.roles_to_search:
            self.roles_to_search.append(role_id)

    def exclude(self, employee_id: str) -> None:
        if employee_id not in self.excluded_ids:
            self.excluded_ids.append(employee_id)

def apply_feedback(
    roles: dict[str, RoleRequirement],
    results: dict[str, RoleResult],
    excluded_ids: list[str],
    ops: list[FeedbackOp],
) -> PlanDraft:
    """Applies `ops` in order and returns the edited plan. Raises
    NeedsClarification if any op is ambiguous - nothing is applied then."""

    draft = PlanDraft(roles=dict(roles), results=dict(results), excluded_ids=list(excluded_ids))

    for op in ops:
        logger.info("Applying feedback op: %s", op.model_dump(exclude_none=True))
        _HANDLERS[op.op](draft, op)

    draft.roles_to_search = [
        role_id for role_id in draft.roles_to_search
        if role_id in draft.roles and len(draft.holders(role_id)) < draft.roles[role_id].count
    ]
    return draft

# ---------- One handler per op ----------

def _add_role(draft: PlanDraft, op: FeedbackOp) -> None:
    if op.new_role is None:
        raise NeedsClarification("Which role should be added, and what skills does it need?")

    role_id = _next_role_id(draft)
    role = RoleRequirement(id=role_id, **op.new_role.model_dump())
    role.skills = [s.lower() for s in role.skills]

    draft.roles[role_id] = role
    draft.set_holders(role_id, [])
    draft.search(role_id)
    draft.notes.append(f"Added role {role.title}.")

def _remove_role(draft: PlanDraft, op: FeedbackOp) -> None:
    role = _get_role(draft, op.role_id)
    freed = [a.name for a in draft.holders(role.id)]

    del draft.roles[role.id]
    note = f"Removed role {role.title}."
    if freed:
        note += f" Freed: {', '.join(freed)}."
    draft.notes.append(note)

def _update_role(draft: PlanDraft, op: FeedbackOp) -> None:
    role = _apply_role_changes(_get_role(draft, op.role_id), op.changes or RoleUpdate())
    draft.roles[role.id] = role
    draft.notes.append(f"Updated role {role.title}.")

    # Keep current holders who still fit the changed role; search for the rest.
    kept = []
    for holder in draft.holders(role.id):
        allocation = role.availability if role.availability is not None else holder.allocation
        employee = employee_repository.find_employee_by_id(holder.employee_id)
        problem = (
            check_candidate(role, employee, allocation) if employee
            else f"{holder.name}: no longer in the employee records"
        )
        if problem:
            draft.notes.append(f"Removed from {role.title} - {problem}.")
            continue
        kept.append(holder.model_copy(update={"allocation": allocation, "role": role.title}))

    if len(kept) > role.count:
        dropped = kept[role.count:]
        kept = kept[:role.count]
        draft.notes.append(
            f"{role.title} now needs {role.count}; dropped {', '.join(a.name for a in dropped)}."
        )

    draft.set_holders(role.id, kept)
    draft.search(role.id)

def _exclude_person(draft: PlanDraft, op: FeedbackOp) -> None:
    name = _require_name(op)

    holder = _find_holder(draft, name)
    if holder:
        role_id, assignment = holder
        draft.exclude(assignment.employee_id)
        draft.set_holders(role_id, [a for a in draft.holders(role_id) if a.employee_id != assignment.employee_id])
        draft.search(role_id)
        draft.notes.append(
            f"Excluded {assignment.name} from the project; looking for another {draft.roles[role_id].title}."
        )
        return

    employee = _resolve_employee(name)
    draft.exclude(employee.id)
    draft.notes.append(f"Excluded {employee.name} from the project (they weren't in the plan).")

def _assign_person(draft: PlanDraft, op: FeedbackOp) -> None:
    name = _require_name(op)
    role = _role_for_assignment(draft, op.role_id, name)
    employee = _resolve_employee(name)
    holders = draft.holders(role.id)

    if any(a.employee_id == employee.id for a in holders):
        draft.notes.append(f"{employee.name} is already assigned as {role.title}.")
        return

    allocation = allocation_for(role, employee)
    problem = check_candidate(role, employee, allocation)
    if problem:
        draft.notes.append(
            f"Could not assign {employee.name} as {role.title} - {problem}. Kept the current assignment."
        )
        return

    elsewhere = _find_holder_by_id(draft, employee.id)
    if elsewhere:
        other_id, _ = elsewhere
        draft.set_holders(other_id, [a for a in draft.holders(other_id) if a.employee_id != employee.id])
        draft.search(other_id)
        draft.notes.append(f"Moved {employee.name} off {draft.roles[other_id].title}.")

    note = f"Assigned {employee.name} as {role.title} at {allocation}%"
    if len(holders) >= role.count:
        replaced = _pick_replaced(holders, op.replace_employee_name, role, employee.name)
        holders = [a for a in holders if a.employee_id != replaced.employee_id]
        note += f", replacing {replaced.name}"

    holders.append(SuggestedAssignment(
        employee_id=employee.id,
        name=employee.name,
        role=role.title,
        role_id=role.id,
        allocation=allocation,
        reason="Assigned at the reviewer's request.",
    ))
    draft.set_holders(role.id, holders)

    if employee.id in draft.excluded_ids:
        draft.excluded_ids.remove(employee.id)
        note += " (no longer excluded)"
    draft.notes.append(note + ".")

_HANDLERS = {
    "add_role": _add_role,
    "remove_role": _remove_role,
    "update_role": _update_role,
    "exclude_person": _exclude_person,
    "assign_person": _assign_person,
}

# ---------- Helpers ----------

def _next_role_id(draft: PlanDraft) -> str:
    """Never reuses an id, even one from a removed role."""
    used = set(draft.roles) | set(draft.results)
    n = 1
    while f"r{n}" in used:
        n += 1
    return f"r{n}"

def _role_list(draft: PlanDraft) -> str:
    return ", ".join(role.title for role in draft.roles.values()) or "none"

def _get_role(draft: PlanDraft, role_id: str | None) -> RoleRequirement:
    if role_id not in draft.roles:
        raise NeedsClarification(f"Which role do you mean? Current roles: {_role_list(draft)}.")
    return draft.roles[role_id]

def _role_for_assignment(draft: PlanDraft, role_id: str | None, name: str) -> RoleRequirement:
    if role_id is None and len(draft.roles) == 1:
        return next(iter(draft.roles.values()))
    if role_id not in draft.roles:
        raise NeedsClarification(f"Which role should {name} take? Current roles: {_role_list(draft)}.")
    return draft.roles[role_id]

def _apply_role_changes(role: RoleRequirement, changes: RoleUpdate) -> RoleRequirement:
    removed = {s.lower() for s in changes.remove_skills}
    skills = [s for s in role.skills if s.lower() not in removed]
    skills += [s.lower() for s in changes.add_skills if s.lower() not in {x.lower() for x in skills}]

    update: dict = {"skills": skills}
    for field_name in ("title", "seniority", "count", "availability"):
        value = getattr(changes, field_name)
        if value is not None:
            update[field_name] = value
    return role.model_copy(update=update)

def _require_name(op: FeedbackOp) -> str:
    if not op.employee_name or not op.employee_name.strip():
        raise NeedsClarification("Which person do you mean?")
    return op.employee_name.strip()

def _find_holder(draft: PlanDraft, name: str) -> tuple[str, SuggestedAssignment] | None:
    """Finds who in the current plan `name` refers to (partial, case-insensitive)."""
    matches = [
        (role_id, a)
        for role_id in draft.roles
        for a in draft.holders(role_id)
        if name.lower() in a.name.lower()
    ]
    if len(matches) > 1:
        options = ", ".join(f"{a.name} ({draft.roles[rid].title})" for rid, a in matches)
        raise NeedsClarification(f"Which '{name}' do you mean: {options}?")
    return matches[0] if matches else None

def _find_holder_by_id(draft: PlanDraft, employee_id: str) -> tuple[str, SuggestedAssignment] | None:
    for role_id in draft.roles:
        for a in draft.holders(role_id):
            if a.employee_id == employee_id:
                return role_id, a
    return None

def _resolve_employee(name: str) -> Employee:
    """Looks `name` up in the employee records; asks if it matches none or several."""
    found = employee_repository.get_employees_by_name(re.escape(name))
    if not found:
        raise NeedsClarification(f"I couldn't find an employee named '{name}'. Who did you mean?")
    if len(found) == 1:
        return found[0]

    exact = [e for e in found if e.name.lower() == name.lower()]
    if len(exact) == 1:
        return exact[0]
    options = ", ".join(f"{e.name} ({e.role})" for e in found[:5])
    raise NeedsClarification(f"Several employees match '{name}': {options}. Which one?")

def _pick_replaced(
    holders: list[SuggestedAssignment], replace_name: str | None, role: RoleRequirement, new_name: str
) -> SuggestedAssignment:
    if len(holders) == 1:
        return holders[0]
    if replace_name:
        matches = [a for a in holders if replace_name.lower() in a.name.lower()]
        if len(matches) == 1:
            return matches[0]
    names = ", ".join(a.name for a in holders)
    raise NeedsClarification(f"{role.title} already has {names}. Who should {new_name} replace?")
