import logging

from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.core.llm import llm
from app.graph.project.candidate_search.prompt import CANDIDATE_SEARCH_PROMPT
from app.graph.project.candidate_search.state import CandidateSearchState
from app.schemas.llm_output import RoleCandidates
from app.tools.employee_tools import (
    get_available_employees,
    get_employees_by_skills,
    search_employees,
)

logger = logging.getLogger(__name__)

CANDIDATE_SEARCH_TOOLS = [get_employees_by_skills, get_available_employees, search_employees]

candidate_prompt = ChatPromptTemplate.from_messages([
    ("system", CANDIDATE_SEARCH_PROMPT),
    MessagesPlaceholder("messages"),
])

llm_with_tools = llm.bind_tools(CANDIDATE_SEARCH_TOOLS)
candidate_chain = candidate_prompt | llm_with_tools

structured_llm = llm.with_structured_output(RoleCandidates)

def candidate_search_node(state: CandidateSearchState) -> dict:
    """Agent node: reads the role-search conversation and either asks for an
    employee-lookup tool, or produces its next message."""

    response = candidate_chain.invoke({"messages": state["messages"]})

    if response.tool_calls:
        for call in response.tool_calls:
            logger.info(
                "Candidate search [%s] requested tool call: %s(%s)",
                state["role"].title, call["name"], call["args"],
            )

    return {"messages": [response]}

def finalize_candidate_node(state: CandidateSearchState) -> dict:
    """Once the role-search conversation has no more tool calls left, parse the
    resolved conversation into the role's distinct candidate list."""

    finalize_request = HumanMessage(
        f"This role needs {state['role'].count} people. "
        "Now output the best distinct candidates as the structured response."
    )
    result = structured_llm.invoke([*state["messages"], finalize_request])
    
    logger.info("Candidate search [%s] result: %s", state["role"].title, result.candidates)
    
    if result.shortfall_note:
        logger.info("Candidate search [%s] shortfall: %s", state["role"].title, result.shortfall_note)

    return {"suggestions": result.candidates, "shortfall_note": result.shortfall_note}
