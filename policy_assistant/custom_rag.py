from __future__ import annotations

import json
import os
from typing import Any
from urllib.request import Request, urlopen

from .retrieval import RetrievalConfigurationError, RetrievalResult


class BedrockOpenSearchRetriever:
    """Custom RAG using a Bedrock embedding model and OpenSearch vector query.

    The OpenSearch index must store ``embedding`` (knn_vector), ``text``, and
    filterable metadata fields including ``audience``, ``policy``, ``section``,
    ``owner``, and ``updated``. In AWS, requests are SigV4-signed with the
    standard boto3/botocore dependency only when this optional mode is enabled.
    """

    name = "bedrock_opensearch"
    label = "Custom RAG (Bedrock + OpenSearch)"

    def __init__(
        self,
        endpoint: str | None = None,
        index_name: str | None = None,
        embedding_model: str | None = None,
        region: str | None = None,
        bedrock_client: Any | None = None,
        http_post: Any | None = None,
    ):
        self.endpoint = (endpoint or os.getenv("POLICY_ASSISTANT_OPENSEARCH_ENDPOINT", "")).rstrip("/")
        self.index_name = index_name or os.getenv("POLICY_ASSISTANT_OPENSEARCH_INDEX", "policy-chunks")
        self.embedding_model = embedding_model or os.getenv("POLICY_ASSISTANT_EMBEDDING_MODEL", "amazon.titan-embed-text-v2:0")
        self.region = region or os.getenv("AWS_REGION", "ca-central-1")
        self.bedrock_client = bedrock_client
        self.http_post = http_post

    @property
    def configured(self) -> bool:
        return bool(self.endpoint)

    def _bedrock(self) -> Any:
        if self.bedrock_client is not None:
            return self.bedrock_client
        try:
            import boto3
        except ImportError as error:
            raise RetrievalConfigurationError("Install boto3 to use the Bedrock + OpenSearch mode.") from error
        return boto3.client("bedrock-runtime", region_name=self.region)

    def _embed(self, question: str) -> list[float]:
        response = self._bedrock().invoke_model(
            modelId=self.embedding_model,
            body=json.dumps({"inputText": question}),
            contentType="application/json",
            accept="application/json",
        )
        payload = json.loads(response["body"].read())
        return payload["embedding"]

    def _signed_post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        if self.http_post is not None:
            return self.http_post(path, body)
        try:
            import boto3
            from botocore.auth import SigV4Auth
            from botocore.awsrequest import AWSRequest
        except ImportError as error:
            raise RetrievalConfigurationError("Install boto3 to use the Bedrock + OpenSearch mode.") from error
        payload = json.dumps(body).encode("utf-8")
        request = AWSRequest(method="POST", url=f"{self.endpoint}{path}", data=payload, headers={"Content-Type": "application/json"})
        credentials = boto3.Session().get_credentials()
        if credentials is None:
            raise RetrievalConfigurationError("AWS credentials are required for the OpenSearch query.")
        SigV4Auth(credentials.get_frozen_credentials(), "es", self.region).add_auth(request)
        signed = Request(request.url, data=payload, headers=dict(request.headers.items()), method="POST")
        with urlopen(signed, timeout=5) as response:
            return json.loads(response.read())

    def search(self, question: str, role: str, limit: int = 3) -> list[RetrievalResult]:
        if not self.configured:
            raise RetrievalConfigurationError("Set POLICY_ASSISTANT_OPENSEARCH_ENDPOINT to enable Bedrock + OpenSearch mode.")
        vector = self._embed(question)
        response = self._signed_post(
            f"/{self.index_name}/_search",
            {
                "size": limit,
                "_source": ["policy", "section", "text", "owner", "updated", "source_uri"],
                "query": {
                    "bool": {
                        "filter": [{"term": {"audience": role}}],
                        "must": [{"knn": {"embedding": {"vector": vector, "k": limit}}}],
                    }
                },
            },
        )
        return [self._result(hit) for hit in response.get("hits", {}).get("hits", [])]

    @staticmethod
    def _result(hit: dict[str, Any]) -> RetrievalResult:
        source = hit.get("_source", {})
        return RetrievalResult(
            policy=str(source.get("policy", "Policy document")),
            section=str(source.get("section", "Retrieved passage")),
            text=str(source.get("text", "")),
            owner=str(source.get("owner", "Policy owner")),
            updated=str(source.get("updated", "Unknown")),
            score=float(hit.get("_score", 0)),
            source_uri=str(source.get("source_uri", "")),
        )
