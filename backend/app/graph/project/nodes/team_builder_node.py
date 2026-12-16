import logging

from app.graph.project.candidate_check import check_candidate
from app.graph.project.state import AgentState
from app.repositories import employee_repository
from app.schemas.llm_output import (
    ResourcePlan,
    RoleRequirement,
    RoleResult,
    SuggestedAssignment,
)

logger = logging.getLogger(__name__)

def team_builder_node(state: AgentState) -> dict:
    """Assembles the plan from each role's current holders. No LLM, no search.
    Re-checks every holder (capacity may have changed since an earlier round,
    or two parallel searches may have picked the same person) and writes the
    cleaned result back, so role_results always matches the plan shown."""

    roles = state.get("roles") or {}
    results = state.get("role_results") or {}
    excluded = set(state.get("excluded_employee_ids") or [])

    taken: set[str] = set()
    final: dict[str, RoleResult] = {}
    for role in roles.values():
        result = results.get(role.id) or RoleResult()
        kept, problems = [], []

        for assignment in result.assignments:
            problem = _recheck(role, assignment, taken, excluded)
            if problem:
                problems.append(problem)
                logger.info("Team builder dropped from [%s]: %s", role.title, problem)
                continue
            taken.add(assignment.employee_id)
            kept.append(assignment)

        shortfall = None
        if len(kept) < role.count:
            shortfall = "; ".join(problems) or result.shortfall or "no qualifying candidates found"
        final[role.id] = RoleResult(assignments=kept, shortfall=shortfall)

    plan = _build_plan(roles, final, state.get("revision_notes") or [])
    logger.info("Team builder result: %s", plan.model_dump())
    return {"resource_plan": plan, "role_results": final}

def _recheck(role: RoleRequirement, assignment: SuggestedAssignment, taken: set[str], excluded: set[str]) -> str | None:
    if assignment.employee_id in taken:
        return f"{assignment.name}: already assigned to another role"
    if assignment.employee_id in excluded:
        return f"{assignment.name}: excluded by the reviewer"

    employee = employee_repository.find_employee_by_id(assignment.employee_id)
    if employee is None:
        return f"{assignment.name}: no longer in the employee records"
    return check_candidate(role, employee, assignment.allocation)

def _build_plan(roles: dict[str, RoleRequirement], results: dict[str, RoleResult], revision_notes: list[str]) -> ResourcePlan:
    suggestions = [a for role_id in roles for a in results[role_id].assignments]
    unfulfilled = [
        f"{role.title}: found {len(results[role.id].assignments)}/{role.count} needed - {results[role.id].shortfall}"
        for role in roles.values()
        if results[role.id].shortfall
    ]
    return ResourcePlan(
        roles=list(roles.values()),
        suggestions=suggestions,
        unfulfilled=unfulfilled,
        notes=_describe_team(suggestions, unfulfilled, revision_notes),
    )

def _describe_team(suggestions: list[SuggestedAssignment], unfulfilled: list[str], revision_notes: list[str]) -> str:
    if suggestions:
        members = "; ".join(f"{s.name} as {s.role} ({s.allocation}% allocation)" for s in suggestions)
        description = f"Team of {len(suggestions)} built: {members}."
    else:
        description = "No team could be built - no suitable candidates were found for any role."

    if unfulfilled:
        description += " Could not fully staff: " + "; ".join(u.rstrip(".") for u in unfulfilled) + "."
    if revision_notes:
        description += " Changes from your feedback: " + " ".join(revision_notes)
    return description
