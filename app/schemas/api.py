from typing import Optional

from pydantic import BaseModel

from app.schemas.llm_output import ExtractProjectDetails, ResourcePlan

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str

class ProjectCreateRequest(BaseModel):
    description: str

class ProjectFeedbackRequest(BaseModel):
    feedback: str

class ProjectPlanResponse(BaseModel):
    thread_id: str
    extracted_project: ExtractProjectDetails
    resource_plan: ResourcePlan
    status: str
    clarification_question: Optional[str] = None
