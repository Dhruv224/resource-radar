from fastapi import APIRouter
from langchain_core.messages import AIMessage, HumanMessage

from app.graph.query.graph import query_graph
from app.schemas.api import QueryRequest, QueryResponse

router = APIRouter(prefix="/query", tags=["query"])

def _extract_text(content) -> str:
    """LLM message content is usually a plain string, but some providers
    (e.g. Gemini) return a list of content blocks instead. Normalize both
    shapes into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "".join(parts)
    return str(content)


@router.post("", response_model=QueryResponse, summary="Ask the Resource Radar query agent a question")
def ask_query_agent(request: QueryRequest) -> QueryResponse:
    past = [
        HumanMessage(t.content) if t.role == "user" else AIMessage(t.content)
        for t in request.history[-10:]
        if t.content.strip() 
    ]
    result = query_graph.invoke({"messages": [*past, HumanMessage(request.question)]})
    answer = _extract_text(result["messages"][-1].content)
    return QueryResponse(answer=answer)
