from fastapi import APIRouter
from langchain_core.messages import HumanMessage

from app.graph.project_graph import project_graph
from app.schemas.api import ProjectCreateRequest, ProjectPlanResponse

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("/create", response_model=ProjectPlanResponse, summary="Extract project details and build a staffed resource plan")
def create_project(request: ProjectCreateRequest) -> ProjectPlanResponse:
    result = project_graph.invoke({"messages": [HumanMessage(request.description)]})
    return ProjectPlanResponse(
        extracted_project=result["extracted_project"],
        resource_plan=result["resource_plan"],
    )
