from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.types import Send

from app.graph.project.nodes.project_details_extractor_node import (
    EXTRACTOR_TOOLS,
    finalize_extraction_node,
    project_details_extractor_node,
)
from app.graph.project.nodes.role_breakdown_node import role_breakdown_node
from app.graph.project.nodes.suggestion_node import find_candidates_node, team_builder_node
from app.graph.project.state import AgentState

workflow = StateGraph(AgentState)

workflow.add_node("extractor", project_details_extractor_node)
workflow.add_node("tools", ToolNode(EXTRACTOR_TOOLS))
workflow.add_node("finalize", finalize_extraction_node)
workflow.add_node("role_breakdown", role_breakdown_node)
workflow.add_node("find_candidates", find_candidates_node)
workflow.add_node("team_builder", team_builder_node)

workflow.add_edge(START, "extractor")
workflow.add_conditional_edges("extractor", tools_condition, {"tools": "tools", END: "finalize"})
workflow.add_edge("tools", "extractor")
workflow.add_edge("finalize", "role_breakdown")


def dispatch_roles(state: AgentState):
    """Fans out one Role Finder run per role - the count of roles is only
    known at runtime, so this uses Send rather than a fixed edge."""

    return [Send("find_candidates", {"role": role}) for role in state["roles"]]

workflow.add_conditional_edges("role_breakdown", dispatch_roles, ["find_candidates"])
workflow.add_edge("find_candidates", "team_builder")
workflow.add_edge("team_builder", END)

project_graph = workflow.compile()
