import logging

from langchain_core.messages import HumanMessage
from langgraph.types import Send

from app.graph.project.candidate_check import check_candidate
from app.graph.project.candidate_search.graph import candidate_search_graph
from app.graph.project.state import AgentState
from app.repositories import employee_repository
from app.schemas.llm_output import RoleRequirement, RoleResult, SuggestedAssignment

logger = logging.getLogger(__name__)

def search_tasks(state: AgentState) -> list[Send]:
    """One search per role in `roles_to_search`, run in parallel. Each search
    keeps the role's current holders and must avoid excluded people and
    anyone already holding another role."""

    roles = state.get("roles") or {}
    results = state.get("role_results") or {}
    excluded = state.get("excluded_employee_ids") or []

    def holders(role_id: str) -> list[SuggestedAssignment]:
        return results[role_id].assignments if role_id in results else []

    tasks = []
    for role_id in state.get("roles_to_search") or []:
        on_other_roles = [a.employee_id for other in roles if other != role_id for a in holders(other)]
        tasks.append(Send("find_candidates", {
            "role": roles[role_id],
            "keep": holders(role_id),
            "avoid_ids": [*excluded, *on_other_roles],
        }))
    return tasks

def find_candidates_node(payload: dict) -> dict:
    """Fills the empty slots of one role: runs the candidate-search subgraph,
    then drops any pick that is excluded or fails the role's requirements."""

    role: RoleRequirement = payload["role"]
    keep: list[SuggestedAssignment] = payload.get("keep", [])
    avoid_ids: set[str] = set(payload.get("avoid_ids", [])) | {a.employee_id for a in keep}

    needed = role.count - len(keep)
    if needed <= 0:
        return {"role_results": {role.id: RoleResult(assignments=keep)}}

    result = candidate_search_graph.invoke({
        "role": role.model_copy(update={"count": needed}),
        "messages": [HumanMessage(_search_request(role, needed, avoid_ids))],
    })

    picked, rejections = [], []
    for suggestion in result["suggestions"] or []:
        problem = _reject_reason(role, suggestion, avoid_ids)
        if problem:
            rejections.append(problem)
            logger.info("Candidate search [%s] rejected: %s", role.title, problem)
            continue
        avoid_ids.add(suggestion.employee_id)
        picked.append(suggestion.model_copy(update={"role": role.title, "role_id": role.id}))

    assignments = keep + picked[:needed]
    shortfall = None
    if len(assignments) < role.count:
        shortfall = "; ".join(rejections) or result.get("shortfall_note") or "no further qualifying candidates found"

    return {"role_results": {role.id: RoleResult(assignments=assignments, shortfall=shortfall)}}

def _search_request(role: RoleRequirement, needed: int, avoid_ids: set[str]) -> str:
    skills = ", ".join(role.skills) if role.skills else "no specific skills - match on role title"
    request = f"Find {needed} candidate(s) for: {role.title} ({skills})"
    
    if role.seniority:
        request += f", seniority {role.seniority}"
    
    if role.availability is not None:
        request += f", requiring at least {role.availability}% availability"
     
    if avoid_ids:
        request += f" Do not pick these employee ids: {', '.join(sorted(avoid_ids))}."
    
    return request

def _reject_reason(role: RoleRequirement, suggestion: SuggestedAssignment, avoid_ids: set[str]) -> str | None:
    if suggestion.employee_id in avoid_ids:
        return f"{suggestion.name}: excluded, already on another role, or picked twice"

    employee = employee_repository.find_employee_by_id(suggestion.employee_id)
    if employee is None:
        return f"{suggestion.name}: id {suggestion.employee_id} not found in employee records"

    return check_candidate(role, employee, suggestion.allocation)
