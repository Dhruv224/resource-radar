from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from app.schemas.llm_output import (
    ExtractProjectDetails,
    ResourcePlan,
    RoleRequirement,
    RoleResult,
)

def merge_role_results(current: Optional[dict], update: Optional[dict]) -> dict:
    """Parallel searches each return {role_id: RoleResult}; a new result for a
    role replaces only that role's entry and leaves the others untouched."""

    return {**(current or {}), **(update or {})}

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    extracted_project: Optional[ExtractProjectDetails]

    roles: Optional[dict[str, RoleRequirement]]                          # role_id -> role
    role_results: Annotated[dict[str, RoleResult], merge_role_results]   # role_id -> who holds it
    roles_to_search: Optional[list[str]]                                 # role_ids the next search runs for
    excluded_employee_ids: Optional[list[str]]                           # project-wide "don't want X"

    resource_plan: Optional[ResourcePlan]
    feedback: Optional[str]
    revision_notes: Optional[list[str]]                                  # notes from the latest revision round
    clarification_question: Optional[str]
