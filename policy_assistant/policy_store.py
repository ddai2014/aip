from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

STOP_WORDS = frozenset("a an the is are to of in on for and or with can may i we you what how when where do does should".split())

@dataclass(frozen=True)
class Match:
    policy: str
    section: str
    text: str
    owner: str
    updated: str
    score: int

class PolicyStore:
    def __init__(self, policies: list[dict]):
        self.policies = policies

    @classmethod
    def from_file(cls, path: Path) -> "PolicyStore":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def search(self, question: str, role: str, limit: int = 3) -> list[Match]:
        terms = {
            word for word in re.findall(r"[a-z0-9]+", question.lower()) 
            if word not in STOP_WORDS
        }
        matches = []
        
        for policy in self.policies:
            if role not in policy.get("audiences", []):
                continue
            for section in policy["sections"]:
                text = f"{section['heading']} {section['text']}".lower()
                score = sum(word in text for word in terms) 
                
                if score:
                    matches.append(
                        Match(
                            policy["title"], 
                            section["heading"], 
                            section["text"], 
                            policy["owner"], 
                            policy["updated"], 
                            score
                        )
                    )
        return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]
