import logging

from langchain_core.prompts import ChatPromptTemplate

from app.core.llm import llm_lite
from app.graph.project.prompt import ROLE_BREAKDOWN_PROMPT
from app.graph.project.state import AgentState
from app.schemas.llm_output import RoleBreakdown

logger = logging.getLogger(__name__)

breakdown_prompt = ChatPromptTemplate.from_messages([
  ("system", ROLE_BREAKDOWN_PROMPT),
  ("human", "{requirement}"),
])

breakdown_llm = llm_lite.with_structured_output(RoleBreakdown)
breakdown_chain = breakdown_prompt | breakdown_llm

def role_breakdown_node(state: AgentState) -> dict:
  """Splits the extracted project's requirement text into the distinct roles
  it needs staffed, so each one can be searched for independently."""

  breakdown = breakdown_chain.invoke({"requirement": state["extracted_project"].requirement})
  logger.info("Role breakdown: %s", breakdown.roles)
  return {"roles": breakdown.roles}