import logging

from langchain_core.prompts import ChatPromptTemplate

from app.core.llm import llm_lite
from app.graph.project.prompt import ROLE_BREAKDOWN_PROMPT
from app.graph.project.state import AgentState
from app.schemas.llm_output import RoleBreakdown, RoleRequirement

logger = logging.getLogger(__name__)

breakdown_prompt = ChatPromptTemplate.from_messages([
  ("system", ROLE_BREAKDOWN_PROMPT),
  ("human", "{requirement}"),
])

breakdown_llm = llm_lite.with_structured_output(RoleBreakdown)
breakdown_chain = breakdown_prompt | breakdown_llm

def role_breakdown_node(state: AgentState) -> dict:
  """Splits the extracted project's requirement text into the distinct roles
  it needs staffed, gives each a stable id ("r1", "r2", ...), and marks every
  role for a search."""

  requirement = (state["extracted_project"].requirement or "").strip()
  if not requirement:
    first = state["messages"][0].content if state.get("messages") else ""
    requirement = first if isinstance(first, str) else str(first)
  breakdown = breakdown_chain.invoke({"requirement": requirement})

  roles = {
    f"r{n}": RoleRequirement(id=f"r{n}", **draft.model_dump())
    for n, draft in enumerate(breakdown.roles, start=1)
  }
  logger.info("Role breakdown: %s", list(roles.values()))

  return {
    "roles": roles,
    "roles_to_search": list(roles.keys()),
    "excluded_employee_ids": [],
    "revision_notes": [],
  }
