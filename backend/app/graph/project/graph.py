from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode

from app.graph.project.nodes.find_candidates_node import find_candidates_node, search_tasks
from app.graph.project.nodes.human_review_node import human_review_node
from app.graph.project.nodes.project_details_extractor_node import (
    EXTRACTOR_TOOLS,
    project_details_extractor_node,
)
from app.graph.project.nodes.revise_plan_node import revise_plan_node
from app.graph.project.nodes.role_breakdown_node import role_breakdown_node
from app.graph.project.nodes.team_builder_node import team_builder_node
from app.graph.project.state import AgentState

# ---------- Routing ----------

def route_to_search(state: AgentState):
    """Searches the roles marked for search, in parallel. If none are marked,
    goes straight to team_builder - an empty Send list would end the graph
    without ever reaching human review."""

    return search_tasks(state) or "team_builder"

def route_after_review(state: AgentState):
    """feedback="" (set by human_review_node on approval) ends the graph;
    anything else goes to revise_plan."""

    return "revise_plan" if state.get("feedback") else END

def route_after_revision(state: AgentState):
    """Unclear feedback goes back to the reviewer with a question; otherwise
    search whatever the revision marked, or rebuild the plan directly."""

    if state.get("clarification_question"):
        return "human_review"
    return route_to_search(state)

# ---------- Graph ----------

workflow = StateGraph(AgentState)

workflow.add_node("extractor", project_details_extractor_node)
workflow.add_node("tools", ToolNode(EXTRACTOR_TOOLS))
workflow.add_node("role_breakdown", role_breakdown_node)
workflow.add_node("find_candidates", find_candidates_node)
workflow.add_node("team_builder", team_builder_node)
workflow.add_node("human_review", human_review_node)
workflow.add_node("revise_plan", revise_plan_node)

workflow.add_edge(START, "extractor")
workflow.add_conditional_edges("extractor", tools_condition, {"tools": "tools", END: "role_breakdown"})
workflow.add_edge("tools", "extractor")

workflow.add_conditional_edges("role_breakdown", route_to_search, ["find_candidates", "team_builder"])
workflow.add_edge("find_candidates", "team_builder")
workflow.add_edge("team_builder", "human_review")

workflow.add_conditional_edges("human_review", route_after_review, ["revise_plan", END])
workflow.add_conditional_edges(
    "revise_plan", route_after_revision, ["human_review", "find_candidates", "team_builder"]
)

check_pointer = MemorySaver()
project_graph = workflow.compile(checkpointer=check_pointer)
