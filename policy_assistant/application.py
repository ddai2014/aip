from __future__ import annotations
from .retrieval import RetrievalConfigurationError, Retriever

class Application:
    def __init__(self, store, retrievers: dict[str, Retriever], default_mode: str = "local_rag"):
        self.store = store
        self.retrievers = retrievers
        self.default_mode = default_mode

    def health(self) -> dict: 
        return {
            "status": "ok", 
            "week": 1, 
                "capabilities": ["grounded_retrieval", "citations", "retrieval_mode_selection"]
            }

    def retrieval_modes(self) -> list[dict]:
        return [
            {"id": mode, "label": retriever.label, "configured": getattr(retriever, "configured", True)}
            for mode, retriever in self.retrievers.items()
        ]

    def catalog(self) -> list[dict]: 
        fields = ("title", "owner", "updated")
        return [
            {field: policy[field] for field in fields} 
            for policy in self.store.policies
            ]

    def chat(self, payload: dict, role: str) -> dict: 
        question = payload.get("question")

        if not isinstance(question, str) or not question.strip():
            raise ValueError("A policy question is required.")

        mode = payload.get("retrieval_mode", self.default_mode)
        if mode not in self.retrievers:
            raise ValueError("Unsupported retrieval mode.")
        try:
            matches = self.retrievers[mode].search(question, role)
        except RetrievalConfigurationError as error:
            raise ValueError(str(error)) from error
        
        if not matches: 
            return {
                "action": "escalate", 
                "answer": "No policy passage found. Contact the policy owner.", 
                "citations": [], 
                "tool_trace": [{"tool": mode, "retrieved_sections": 0, "role_filter": role}]
                }

        return {
            "action": "answer", 
            "answer": " ".join(item.text for item in matches), 
            "citations": [
                {
                    "policy": item.policy, 
                    "section": item.section, 
                    "owner": item.owner, 
                    "updated": item.updated,
                    "source_uri": item.source_uri,
                } for item in matches
                ], 
            "tool_trace": [
                {"tool": mode, "retrieved_sections": len(matches), "role_filter": role},
                {"tool": "extractive_grounded_answer"}
                ]
            }

    def metrics(self) -> None: 
        return None

    def evaluate(self) -> None: 
        return None
