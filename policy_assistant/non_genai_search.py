from __future__ import annotations

from .policy_store import PolicyStore
from .retrieval import RetrievalResult


class NonGenAiSearchRetriever:
    """Keyword search option that returns snippets rather than synthesized RAG context."""

    name = "non_genai_search"
    label = "Non-GenAI policy search"

    def __init__(self, store: PolicyStore):
        self.store = store

    def search(self, question: str, role: str, limit: int = 3) -> list[RetrievalResult]:
        return [
            RetrievalResult(
                policy=item.policy,
                section=item.section,
                text=f"Search result: {item.section}. {item.text}",
                owner=item.owner,
                updated=item.updated,
                score=float(item.score),
            )
            for item in self.store.search(question, role, limit)
        ]
