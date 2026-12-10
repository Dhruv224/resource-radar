from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.graph.query.nodes.query_node import query_node
from app.graph.query.state import QueryState
from app.tools import ALL_TOOLS

workflow = StateGraph(QueryState)

workflow.add_node("query", query_node)
workflow.add_node("tools", ToolNode(ALL_TOOLS))

workflow.add_edge(START, "query")
workflow.add_conditional_edges("query", tools_condition)
workflow.add_edge("tools", "query")

query_graph = workflow.compile()
