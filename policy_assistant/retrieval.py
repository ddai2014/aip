from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class RetrievalResult:
    policy: str
    section: str
    text: str
    owner: str
    updated: str
    score: float
    source_uri: str = ""


class Retriever(Protocol):
    """A retrieval implementation must enforce the supplied trusted role."""

    name: str
    label: str

    def search(self, question: str, role: str, limit: int = 3) -> list[RetrievalResult]: ...


class RetrievalConfigurationError(RuntimeError):
    """Raised when an optional AWS retrieval mode has not been configured."""
