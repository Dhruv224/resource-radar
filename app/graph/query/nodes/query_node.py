from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.core.llm import llm
from app.graph.query.prompt import QUERY_PROMPT
from app.graph.query.state import QueryState
from app.tools import ALL_TOOLS

query_prompt = ChatPromptTemplate.from_messages([
    ("system", QUERY_PROMPT),
    MessagesPlaceholder("messages"),
])

llm_with_tools = llm.bind_tools(ALL_TOOLS)
query_chain = query_prompt | llm_with_tools

def query_node(state: QueryState) -> dict:
    """Agent node: runs the conversation through the prompt template and asks
    the LLM (bound to the Resource Radar tools) for its next message or tool call."""
    
    response = query_chain.invoke({"messages": state["messages"]})
    return {"messages": [response]}
