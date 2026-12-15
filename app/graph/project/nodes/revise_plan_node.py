import logging

from langchain_core.prompts import ChatPromptTemplate

from app.core.llm import llm
from app.graph.project.plan_edits import NeedsClarification, apply_feedback
from app.graph.project.prompt import REVISE_PLAN_PROMPT
from app.graph.project.state import AgentState
from app.schemas.llm_output import FeedbackInterpretation

logger = logging.getLogger(__name__)

revise_prompt = ChatPromptTemplate.from_messages([
    ("system", REVISE_PLAN_PROMPT),
    ("human", "{context}"),
])

revise_chain = revise_prompt | llm.with_structured_output(FeedbackInterpretation)

def _describe_plan(state: AgentState) -> str:
    """The current roles and who holds them, plus the feedback, as plain text."""

    results = state.get("role_results") or {}
    lines = ["Current roles:"]
    for role in state["roles"].values():
        holders = results[role.id].assignments if role.id in results else []
        held_by = ", ".join(f"{a.name} ({a.allocation}%)" for a in holders) or "nobody yet"
        availability = f"{role.availability}%" if role.availability is not None else "not set"
        lines.append(
            f"- {role.id}: {role.title} | skills: {', '.join(role.skills) or 'none'} | "
            f"seniority: {role.seniority or 'any'} | count: {role.count} | "
            f"availability: {availability} | held by: {held_by}"
        )
    lines.append(f"\nReviewer feedback: {state['feedback']}")
    return "\n".join(lines)

def revise_plan_node(state: AgentState) -> dict:
    """Turns reviewer feedback into a list of changes (one LLM call), then
    applies them in code. Outcome is one of: a clarifying question (plan
    untouched), or updated roles plus the roles that need a new search."""

    interpretation = revise_chain.invoke({"context": _describe_plan(state)})
    logger.info("Feedback interpretation: %s", interpretation.model_dump(exclude_none=True))

    if interpretation.clarification_question:
        return {"clarification_question": interpretation.clarification_question}

    if not interpretation.ops:
        return {
            "roles_to_search": [],
            "revision_notes": ["No changes were requested, so the plan is unchanged."],
        }

    try:
        draft = apply_feedback(
            roles=state["roles"],
            results=state.get("role_results") or {},
            excluded_ids=state.get("excluded_employee_ids") or [],
            ops=interpretation.ops,
        )
    except NeedsClarification as question:
        logger.info("Revision needs clarification: %s", question)
        return {"clarification_question": str(question)}

    logger.info("Revision done; searching roles %s. Notes: %s", draft.roles_to_search, draft.notes)
    return {
        "roles": draft.roles,
        "role_results": draft.results,
        "excluded_employee_ids": draft.excluded_ids,
        "roles_to_search": draft.roles_to_search,
        "revision_notes": draft.notes,
    }
