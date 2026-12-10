from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.graph.project.candidate_search.nodes.candidate_search_node import (
    CANDIDATE_SEARCH_TOOLS,
    candidate_search_node,
    finalize_candidate_node,
)
from app.graph.project.candidate_search.state import CandidateSearchState

workflow = StateGraph(CandidateSearchState)

workflow.add_node("search", candidate_search_node)
workflow.add_node("tools", ToolNode(CANDIDATE_SEARCH_TOOLS))
workflow.add_node("finalize", finalize_candidate_node)

workflow.add_edge(START, "search")
workflow.add_conditional_edges("search", tools_condition, {"tools": "tools", END: "finalize"})
workflow.add_edge("tools", "search")
workflow.add_edge("finalize", END)

candidate_search_graph = workflow.compile()