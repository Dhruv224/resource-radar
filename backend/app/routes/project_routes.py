import json
import logging
import uuid

from typing import Iterator, Optional

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph.project.graph import project_graph
from app.core.constants import DEFAULT_LIMIT, MAX_LIMIT
from app.models.project import Project
from app.repositories import assignment_repository, project_repository
from app.schemas.api import ProjectDetailResponse, ProjectCreateRequest, ProjectFeedbackRequest, ProjectPlanResponse

router = APIRouter(prefix="/projects", tags=["projects"])
logger = logging.getLogger(__name__)

def _to_response(thread_id: str, result: dict, status: str) -> ProjectPlanResponse:
    question = result.get("clarification_question")
    return ProjectPlanResponse(
        thread_id=thread_id,
        extracted_project=result["extracted_project"],
        resource_plan=result["resource_plan"],
        status="needs_clarification" if question else status,
        clarification_question=question,
    )

def _sse(event: dict) -> str:
    return f"data: {json.dumps(event)}\n\n"

def _stream_run(graph_input, thread_id: str) -> Iterator[str]:
    """Runs the project graph and yields server-sent events: one {"type":"step"}
    per finished node, then a final {"type":"result"} (same shape as the plain
    endpoints) or {"type":"error"}. The graph pauses at human_review, so after
    the stream ends the plan is read back from the checkpointed state."""

    config = {"configurable": {"thread_id": thread_id}}
    try:
        for update in project_graph.stream(graph_input, config=config, stream_mode="updates"):
            for node in update:
                if node != "__interrupt__":
                    yield _sse({"type": "step", "node": node})
        values = project_graph.get_state(config).values
        response = _to_response(thread_id, values, "awaiting_review")
        yield _sse({"type": "result", "plan": response.model_dump(mode="json")})
    except Exception as exc: 
        logger.exception("Streaming project run failed")
        yield _sse({"type": "error", "message": str(exc) or "The agent failed unexpectedly."})

def _stream_response(graph_input, thread_id: str) -> StreamingResponse:
    return StreamingResponse(
        _stream_run(graph_input, thread_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

@router.post("/create/stream", summary="Like /create, but streams progress events (SSE) while the agents run")
def create_project_stream(request: ProjectCreateRequest) -> StreamingResponse:
    thread_id = str(uuid.uuid4())
    return _stream_response({"messages": [HumanMessage(request.description)]}, thread_id)

@router.post("/{thread_id}/feedback/stream", summary="Like /feedback, but streams progress events (SSE)")
def submit_feedback_stream(thread_id: str, request: ProjectFeedbackRequest) -> StreamingResponse:
    return _stream_response(Command(resume=request.feedback), thread_id)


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

@router.get("", response_model=list[Project], summary="List projects, optionally filtered")
def list_projects(
    client: Optional[str] = None,
    status: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
) -> list[Project]:
    return project_repository.search_projects(client=client, status=status, keyword=keyword, limit=limit)

@router.get("/{project_id}", response_model=ProjectDetailResponse, summary="Get a project and its team")
def get_project(project_id: str) -> ProjectDetailResponse:
    project = project_repository.get_project_by_id(project_id)
    team = assignment_repository.get_project_team(project_id)
    return ProjectDetailResponse(project=project, team=team)
