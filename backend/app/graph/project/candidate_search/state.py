from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from app.schemas.llm_output import RoleRequirement, SuggestedAssignment

class CandidateSearchState(TypedDict):
    role: RoleRequirement
    messages: Annotated[list[BaseMessage], add_messages]
    suggestions: Optional[list[SuggestedAssignment]]
    shortfall_note: Optional[str]
