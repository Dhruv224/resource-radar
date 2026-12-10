from pydantic import BaseModel

from app.schemas.llm_output import ExtractProjectDetails, ResourcePlan

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str

class ProjectCreateRequest(BaseModel):
    description: str

class ProjectPlanResponse(BaseModel):
    extracted_project: ExtractProjectDetails
    resource_plan: ResourcePlan
