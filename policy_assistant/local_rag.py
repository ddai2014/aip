from __future__ import annotations

from .policy_store import PolicyStore
from .retrieval import RetrievalResult


class LocalRagRetriever:
    """Local, extractive RAG baseline used by tests and offline study."""

    name = "local_rag"
    label = "Local RAG (extractive)"

    def __init__(self, store: PolicyStore):
        self.store = store

    def search(self, question: str, role: str, limit: int = 3) -> list[RetrievalResult]:
        return [
            RetrievalResult(
                policy=item.policy,
                section=item.section,
                text=item.text,
                owner=item.owner,
                updated=item.updated,
                score=float(item.score),
            )
            for item in self.store.search(question, role, limit)
        ]
