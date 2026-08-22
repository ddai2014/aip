from __future__ import annotations

import json
from pathlib import Path


class Application:
    def __init__(self, data_path: Path): 
        self.policies = json.loads(data_path.read_text(encoding="utf-8"))

    def health(self) -> dict: 
        return {"status": "ok", "week": 0, "capabilities": []}

    def catalog(self) -> list[dict]: 
        fields = ("title", "owner", "updated")
        return [
            {field: policy[field] for field in fields} 
            for policy in self.policies
            ]

    def chat(self, payload: dict, role: str) -> dict: 
        return {"action": "not_ready",
                 "answer": "Policy retrieval is introduced in Week 1.", 
                 "citations": [], 
                 "tool_trace": []
                 }

    def metrics(self) -> None: 
        return None

    def evaluate(self) -> None: 
        return None
