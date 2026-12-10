import operator
from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from app.schemas.llm_output import (
    ExtractProjectDetails,
    ResourcePlan,
    RoleRequirement,
    SuggestedAssignment,
)

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    extracted_project: Optional[ExtractProjectDetails]
    roles: Optional[list[RoleRequirement]]
    role_suggestions: Annotated[list[SuggestedAssignment], operator.add]
    unfulfilled_roles: Annotated[list[str], operator.add]
    resource_plan: Optional[ResourcePlan]
