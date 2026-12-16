import logging

from langgraph.types import interrupt

from app.graph.project.state import AgentState

logger = logging.getLogger(__name__)

def human_review_node(state: AgentState) -> dict:
    """Pauses the graph here until a human reviews the current resource plan.
    Resumed via Command(resume=...): "__approved__" ends the graph, any other
    text is treated as feedback and triggers a revision pass. Translated here
    into one plain convention the rest of the graph relies on: feedback=""
    means approved, anything truthy means revise.

    If the last revision asked a clarifying question, the reply is combined
    with the original feedback and the question, so the next revision pass
    has the full context and not just a bare answer like "the frontend one"."""

    question = state.get("clarification_question")

    payload = {
        "resource_plan": state["resource_plan"].model_dump(),
        "message": "Review this plan, then call /approve to finish it or /feedback to request changes.",
    }
    if question:
        payload["clarification_question"] = question

    response = interrupt(payload)
    logger.info("Human review resumed with: %s", response)

    if response == "__approved__":
        feedback = ""
    elif question:
        feedback = (
            f'Earlier feedback: "{state.get("feedback")}". '
            f'You asked: "{question}". Reviewer answered: "{response}"'
        )
    else:
        feedback = response

    return {"feedback": feedback, "clarification_question": None}
