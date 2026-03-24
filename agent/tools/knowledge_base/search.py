from .documents import KnowledgeDocument, knowledge_base


def search_knowledge_base(query: str, top_k: int = 3) -> list[KnowledgeDocument]:
    if not query.strip():
        return knowledge_base[:top_k]

    query_lower = query.lower()
    scored: list[tuple[KnowledgeDocument, int]] = []

    for doc in knowledge_base:
        score = 0
        if query_lower in doc.title.lower():
            score += 3
        if query_lower in doc.category.lower():
            score += 2
        if query_lower in doc.content.lower():
            score += 1

        # Also check individual words for partial matching
        for word in query_lower.split():
            if len(word) <= 2:
                continue
            if word in doc.title.lower():
                score += 3
            if word in doc.content.lower():
                score += 1

        if score > 0:
            scored.append((doc, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return [doc for doc, _ in scored[:top_k]]
