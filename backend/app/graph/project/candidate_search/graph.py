from langgraph.graph import START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.graph.project.candidate_search.nodes.candidate_search_node import (
    CANDIDATE_SEARCH_TOOLS,
    candidate_search_node,
)
from app.graph.project.candidate_search.state import CandidateSearchState

workflow = StateGraph(CandidateSearchState)

workflow.add_node("search", candidate_search_node)
workflow.add_node("tools", ToolNode(CANDIDATE_SEARCH_TOOLS))

workflow.add_edge(START, "search")
workflow.add_conditional_edges("search", tools_condition)
workflow.add_edge("tools", "search")

candidate_search_graph = workflow.compile()