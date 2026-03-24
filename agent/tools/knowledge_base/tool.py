from strands import tool

from .search import search_knowledge_base


@tool
def search_knowledge_base_tool(query: str) -> dict:
    """Search the Davis Instruments knowledge base for information about calibrating, setting, and clearing weather station variables.

    Returns the most relevant documents based on the query.

    Args:
        query: Search query about Davis weather station operations, calibration, settings, or variables.
    """
    results = search_knowledge_base(query, top_k=3)
    return {
        "documents": [
            {
                "id": doc.id,
                "title": doc.title,
                "category": doc.category,
                "content": doc.content,
            }
            for doc in results
        ],
        "count": len(results),
    }
