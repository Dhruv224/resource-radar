import logging

from langchain_core.messages import HumanMessage

from app.graph.project.candidate_search.graph import candidate_search_graph
from app.graph.project.state import AgentState
from app.repositories import employee_repository
from app.schemas.llm_output import ResourcePlan, RoleRequirement

logger = logging.getLogger(__name__)

def _meets_requirement(role: RoleRequirement, suggestion) -> bool:
    """The model doesn't reliably exclude a candidate who fails the role's
    actual requirement on its own - checked here instead."""

    employee = employee_repository.get_employee_by_id(suggestion.employee_id)

    if role.availability is not None and 100 - employee.allocation < role.availability:
        return False

    if role.skills:
        required = {s.lower() for s in role.skills}
        if not required & {s.lower() for s in employee.skills}:
            return False
    elif role.title.lower() not in employee.role.lower() and employee.role.lower() not in role.title.lower():
        return False

    return True


def find_candidates_node(payload: dict) -> dict:
    """Role Finder: runs the candidate-search subgraph for a single role.
    This is the function LangGraph's Send dispatches to, once per role -
    each instance runs concurrently with the others."""

    role: RoleRequirement = payload["role"]
    availability_clause = f", requiring at least {role.availability}% availability" if role.availability is not None else ""
    result = candidate_search_graph.invoke({
        "role": role,
        "messages": [
            HumanMessage(
                f"Find {role.count} candidate(s) for: {role.title} "
                f"({', '.join(role.skills)}){availability_clause}"
            )
        ],
    })
    suggestions = result["suggestions"]

    for s in suggestions:
        s.role = role.title

    suggestions = [s for s in suggestions if _meets_requirement(role, s)]

    output: dict = {"role_suggestions": suggestions}
    if len(suggestions) < role.count:
        detail = result.get("shortfall_note") or "no further qualifying candidates found"
        output["unfulfilled_roles"] = [
            f"{role.title}: found {len(suggestions)}/{role.count} needed - {detail}"
        ]
    return output


def _describe_team(suggestions: list, unfulfilled: list[str]) -> str:
    """Builds a plain-text summary of the assembled team"""

    if suggestions:
        members = "; ".join(
            f"{s.name} as {s.role} ({s.allocation}% allocation)" for s in suggestions
        )
        description = f"Team of {len(suggestions)} built: {members}."
    else:
        description = "No team could be built - no suitable candidates were found for any role."

    if unfulfilled:
        description += " Could not fully staff: " + "; ".join(unfulfilled) + "."

    return description


def team_builder_node(state: AgentState) -> dict:
    """Team Builder: fans in every Role Finder's result into one plan.
    Deterministic - drops duplicate employees across roles, keeping the
    first (highest-priority) role they were matched for."""

    seen_employees: set[str] = set()
    deduped = []
    for suggestion in state["role_suggestions"]:
        if suggestion.employee_id in seen_employees:
            logger.info("Team builder: dropping duplicate suggestion for %s", suggestion.name)
            continue
        seen_employees.add(suggestion.employee_id)
        deduped.append(suggestion)

    unfulfilled = state.get("unfulfilled_roles", [])
    plan = ResourcePlan(suggestions=deduped, unfulfilled=unfulfilled, notes=_describe_team(deduped, unfulfilled))
    logger.info("Team builder result: %s", plan.model_dump())
    return {"resource_plan": plan}
