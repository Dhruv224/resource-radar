
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field

class ExtractProjectDetails(BaseModel):
    client: str
    name: str
    requirement: str
    start_date: Optional[date]
    status: str = "active"

# ---------- Roles ----------

class RoleDraft(BaseModel):
    """A role as the LLM describes it - no id, the code assigns that."""
    title: str
    skills: list[str]
    seniority: Optional[str] = None
    count: int = 1
    availability: Optional[int] = None

class RoleRequirement(RoleDraft):
    """A role in the plan. `id` (e.g. "r1") is stable across revision rounds,
    so assignments never depend on the title staying the same."""
    id: str

class RoleBreakdown(BaseModel):
    roles: list[RoleDraft]

# ---------- Candidates ----------

class SuggestedAssignment(BaseModel):
    employee_id: str
    name: str
    role: str
    allocation: int
    reason: str
    role_id: str = Field(default="", description="Leave empty - filled in by the system.")

class RoleCandidates(BaseModel):
    candidates: list[SuggestedAssignment]
    shortfall_note: Optional[str] = None

class RoleResult(BaseModel):
    """Who currently holds one role, plus why it is short (if it is)."""
    assignments: list[SuggestedAssignment] = []
    shortfall: Optional[str] = None

# ---------- Feedback ----------

class RoleUpdate(BaseModel):
    """Fields to change on an existing role; anything left empty stays as is."""
    title: Optional[str] = None
    add_skills: list[str] = []
    remove_skills: list[str] = []
    seniority: Optional[str] = None
    count: Optional[int] = None
    availability: Optional[int] = None

class FeedbackOp(BaseModel):
    """One change requested by the reviewer."""
    op: Literal["add_role", "update_role", "remove_role", "exclude_person", "assign_person"]
    role_id: Optional[str] = Field(default=None, description="Id of the existing role this change targets, e.g. 'r1'.")
    new_role: Optional[RoleDraft] = Field(default=None, description="Only for add_role.")
    changes: Optional[RoleUpdate] = Field(default=None, description="Only for update_role.")
    employee_name: Optional[str] = Field(default=None, description="Only for exclude_person / assign_person.")
    replace_employee_name: Optional[str] = Field(
        default=None, description="Only for assign_person: who they replace, if the role has several people."
    )

class FeedbackInterpretation(BaseModel):
    ops: list[FeedbackOp] = []
    clarification_question: Optional[str] = Field(
        default=None, description="Set only when the feedback is ambiguous; then leave ops empty."
    )

# ---------- Plan ----------

class ResourcePlan(BaseModel):
    roles: list[RoleRequirement] = []
    suggestions: list[SuggestedAssignment]
    unfulfilled: list[str] = []
    notes: Optional[str] = None
