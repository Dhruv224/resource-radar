import logging

from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.core.llm import llm
from app.core.logging_utils import format_tool_call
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
    employee-lookup tool, or - once there are no more tool calls - parses it
    directly into the role's distinct candidate list."""

    response = candidate_chain.invoke({"messages": state["messages"]})

    if response.tool_calls:
        for call in response.tool_calls:
            logger.info(
                "Candidate search [%s] requested tool call: %s",
                state["role"].title, format_tool_call(call["name"], call["args"]),
            )
        return {"messages": [response]}

    finalize_request = HumanMessage(
        f"This role needs {state['role'].count} people. "
        "Now output the best distinct candidates as the structured response."
    )
    result = structured_llm.invoke([*state["messages"], response, finalize_request])
    logger.info("Candidate search [%s] result: %s", state["role"].title, result.candidates)
    
    if result.shortfall_note:
        logger.info("Candidate search [%s] shortfall: %s", state["role"].title, result.shortfall_note)

    return {"messages": [response], "suggestions": result.candidates, "shortfall_note": result.shortfall_note}
