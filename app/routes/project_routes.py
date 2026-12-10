from fastapi import APIRouter
from langchain_core.messages import HumanMessage

from app.graph.project_graph import project_graph
from app.schemas.api import ProjectCreateRequest
from app.schemas.llm_output import RoleRequirement

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("/create", response_model= list[RoleRequirement], summary="Extract structured project details from a free-text description")
def create_project(request: ProjectCreateRequest) -> list[RoleRequirement]:
    result = project_graph.invoke({"messages": [HumanMessage(request.description)]})
    return result["roles"]
