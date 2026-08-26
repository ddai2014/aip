import os
from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from policy_assistant.application import Application
from policy_assistant.custom_rag import BedrockOpenSearchRetriever
from policy_assistant.local_rag import LocalRagRetriever
from policy_assistant.managed_rag import BedrockKnowledgeBaseRetriever
from policy_assistant.non_genai_search import NonGenAiSearchRetriever
from policy_assistant.policy_store import PolicyStore
from policy_assistant.web import WebServer

ROOT = Path(__file__).parent
STORE = PolicyStore.from_file(ROOT / "data" / "policies.json")
APPLICATION = Application(
    STORE,
    {
        "local_rag": LocalRagRetriever(STORE),
        "non_genai_search": NonGenAiSearchRetriever(STORE),
        "knowledge_bases": BedrockKnowledgeBaseRetriever(),
        "bedrock_opensearch": BedrockOpenSearchRetriever(),
    },
)

def answer(question: object) -> dict:
    return APPLICATION.chat({"question": question}, "employee")

if __name__ == "__main__":
    WebServer(APPLICATION, ROOT / "public").serve_forever()
