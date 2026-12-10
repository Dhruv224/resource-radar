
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

class RoleBreakdown(BaseModel):
    roles: list[RoleRequirement]