from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.config.llm import queryLLM
from app.constants.prompts import PROMPT
from app.graph.state import AgentState
from app.tools import ALL_TOOLS

query_prompt = ChatPromptTemplate.from_messages([
    ("system", PROMPT),
    MessagesPlaceholder("messages"),
])

llm_with_tools = queryLLM.bind_tools(ALL_TOOLS)
query_chain = query_prompt | llm_with_tools

def query_node(state: AgentState) -> dict:
    """Agent node: runs the conversation through the prompt template and asks
    the LLM (bound to the Resource Radar tools) for its next message or tool call."""
    
    response = query_chain.invoke({"messages": state["messages"]})
    return {"messages": [response]}
