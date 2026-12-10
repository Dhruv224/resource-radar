import logging

from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.core.llm import llm_lite
from app.graph.project.prompt import PROJECT_DETAIL_EXTRACTOR_PROMPT
from app.graph.project.state import AgentState
from app.schemas.llm_output import ExtractProjectDetails
from app.tools.date_tools import get_default_start_date

logger = logging.getLogger(__name__)

EXTRACTOR_TOOLS = [get_default_start_date]

extractor_prompt = ChatPromptTemplate.from_messages([
    ("system", PROJECT_DETAIL_EXTRACTOR_PROMPT),
    MessagesPlaceholder("messages"),
])

llm_with_tools = llm_lite.bind_tools(EXTRACTOR_TOOLS)
extractor_chain = extractor_prompt | llm_with_tools

structured_llm = llm_lite.with_structured_output(ExtractProjectDetails)

def project_details_extractor_node(state: AgentState) -> dict:
    """Agent node: reads the project description conversation and either asks for
    a tool to resolve a missing detail, or produces its next message."""

    response = extractor_chain.invoke({"messages": state["messages"]})

    if response.tool_calls:
        for call in response.tool_calls:
            logger.info("Extractor requested tool call: %s(%s)", call["name"], call["args"])

    return {"messages": [response]}

def finalize_extraction_node(state: AgentState) -> dict:
    """Once the extraction conversation has no more tool calls left, parse the
    resolved conversation into a structured ExtractProjectDetails object."""

    finalize_request = HumanMessage(
        "Now output the extracted project details as the structured response."
    )
    extracted = structured_llm.invoke([*state["messages"], finalize_request])
    logger.info("Finalized extraction: %s", extracted.model_dump())
    return {"extracted_project": extracted}
