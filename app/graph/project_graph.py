from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent_nodes.project_details_extractor_node import (
    EXTRACTOR_TOOLS,
    finalize_extraction_node,
    project_details_extractor_node,
)
from app.agent_nodes.role_breakdown_node import role_breakdown_node
from app.graph.state import AgentState

workflow = StateGraph(AgentState)

workflow.add_node("extractor", project_details_extractor_node)
workflow.add_node("tools", ToolNode(EXTRACTOR_TOOLS))
workflow.add_node("finalize", finalize_extraction_node)
workflow.add_node("role_breakdown", role_breakdown_node)

workflow.add_edge(START, "extractor")
workflow.add_conditional_edges("extractor", tools_condition, {"tools": "tools", END: "finalize"})
workflow.add_edge("tools", "extractor")
workflow.add_edge("finalize", "role_breakdown")
workflow.add_edge("role_breakdown", END)

project_graph = workflow.compile()
