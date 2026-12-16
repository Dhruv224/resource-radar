from typing import Annotated, Literal, Optional

from pydantic import BaseModel, StringConstraints

from app.models.employee import Employee
from app.models.project import Project
from app.schemas.llm_output import ExtractProjectDetails, ResourcePlan

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class QueryRequest(BaseModel):
    question: NonBlank
    history: list[ChatTurn] = []

class QueryResponse(BaseModel):
    answer: str

class ProjectCreateRequest(BaseModel):
    description: NonBlank

class ProjectFeedbackRequest(BaseModel):
    feedback: NonBlank

class ProjectPlanResponse(BaseModel):
    thread_id: str
    extracted_project: ExtractProjectDetails
    resource_plan: ResourcePlan
    status: str
    clarification_question: Optional[str] = None

class ProjectDetailResponse(BaseModel):
    project: Project
    team: list[dict]

class EmployeeDetailResponse(BaseModel):
    employee: Employee
    projects: list[dict]
