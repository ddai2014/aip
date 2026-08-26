from __future__ import annotations

import os
from typing import Any

from .retrieval import RetrievalConfigurationError, RetrievalResult


class BedrockKnowledgeBaseRetriever:
    """Managed RAG retrieval through Amazon Bedrock Knowledge Bases.

    Every indexed chunk must include a single, filterable metadata field named
    ``audience`` (or the name in POLICY_ASSISTANT_KB_ROLE_FIELD). The caller's
    role comes from a trusted authentication layer, never from model output.
    """

    name = "knowledge_bases"
    label = "Managed RAG (Bedrock Knowledge Bases)"

    def __init__(
        self,
        knowledge_base_id: str | None = None,
        role_field: str | None = None,
        client: Any | None = None,
    ):
       
        self.knowledge_base_id = knowledge_base_id or os.getenv("POLICY_ASSISTANT_KB_ID")
        self.role_field = role_field or os.getenv("POLICY_ASSISTANT_KB_ROLE_FIELD", "audience")
        self.client = client

    @property
    def configured(self) -> bool:
        return bool(self.knowledge_base_id)

    def _client(self) -> Any:
        if self.client is not None:
            return self.client
        try:
            import boto3
        except ImportError as error:
            raise RetrievalConfigurationError("Install boto3 to use the Bedrock Knowledge Bases mode.") from error
        return boto3.client("bedrock-agent-runtime")

    def search(self, question: str, role: str, limit: int = 3) -> list[RetrievalResult]:
        if not self.configured:
            raise RetrievalConfigurationError("Set POLICY_ASSISTANT_KB_ID to enable Bedrock Knowledge Bases mode.")

        response = self._client().retrieve(
            knowledgeBaseId=self.knowledge_base_id,
            retrievalQuery={"text": question},
            retrievalConfiguration={
                "managedSearchConfiguration": {
                    "numberOfResults": limit,
                    "filter": {"equals": {"key": self.role_field, "value": role}},
                }
            },
        )
        return [self._result(item) for item in response.get("retrievalResults", [])]

    @staticmethod
    def _result(item: dict[str, Any]) -> RetrievalResult:
        metadata = item.get("metadata", {})
        location = item.get("location", {})
        source_uri = location.get("s3Location", {}).get("uri", location.get("webLocation", {}).get("url", ""))
        return RetrievalResult(
            policy=str(metadata.get("policy_id", metadata.get("title", "Managed policy document"))),
            section=str(metadata.get("section", "Retrieved passage")),
            text=str(item.get("content", {}).get("text", "")),
            owner=str(metadata.get("owner", "Policy owner")),
            updated=str(metadata.get("updated", metadata.get("effective_date", "Unknown"))),
            score=float(item.get("score", 0)),
            source_uri=source_uri,
        )
