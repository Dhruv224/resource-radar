import uuid

from fastapi import APIRouter
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph.project.graph import project_graph
from app.schemas.api import ProjectCreateRequest, ProjectFeedbackRequest, ProjectPlanResponse

router = APIRouter(prefix="/projects", tags=["projects"])


def _to_response(thread_id: str, result: dict, status: str) -> ProjectPlanResponse:
    question = result.get("clarification_question")
    return ProjectPlanResponse(
        thread_id=thread_id,
        extracted_project=result["extracted_project"],
        resource_plan=result["resource_plan"],
        status="needs_clarification" if question else status,
        clarification_question=question,
    )

@router.post("/create", response_model=ProjectPlanResponse, summary="Extract project details, build a resource plan, and pause for human review")
def create_project(request: ProjectCreateRequest) -> ProjectPlanResponse:
    thread_id = str(uuid.uuid4())
    result = project_graph.invoke(
        {"messages": [HumanMessage(request.description)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    return _to_response(thread_id, result, "awaiting_review")


@router.post("/{thread_id}/feedback", response_model=ProjectPlanResponse, summary="Give feedback on a plan awaiting review, triggering a revision")
def submit_feedback(thread_id: str, request: ProjectFeedbackRequest) -> ProjectPlanResponse:
    result = project_graph.invoke(
        Command(resume=request.feedback),
        config={"configurable": {"thread_id": thread_id}},
    )
    return _to_response(thread_id, result, "awaiting_review")


@router.post("/{thread_id}/approve", response_model=ProjectPlanResponse, summary="Approve a plan awaiting review")
def approve_project(thread_id: str) -> ProjectPlanResponse:
    result = project_graph.invoke(
        Command(resume="__approved__"),
        config={"configurable": {"thread_id": thread_id}},
    )
    return _to_response(thread_id, result, "approved")
