
from pydantic import BaseModel
from typing import Optional

from datetime import date

class ExtractProjectDetails(BaseModel):
    client: str
    name: str
    requirement: str
    start_date: Optional[date]
    status: str = "active"

class RoleRequirement(BaseModel):
    title: str
    skills: list[str]
    seniority: Optional[str] = None
    count: int = 1
    availability: Optional[int] = None

class RoleBreakdown(BaseModel):
    roles: list[RoleRequirement]

class SuggestedAssignment(BaseModel):
    employee_id: str
    name: str
    role: str
    allocation: int
    reason: str

class RoleCandidates(BaseModel):
    candidates: list[SuggestedAssignment]
    shortfall_note: Optional[str] = None

class ResourcePlan(BaseModel):
    suggestions: list[SuggestedAssignment]
    unfulfilled: list[str] = []
    notes: Optional[str] = None