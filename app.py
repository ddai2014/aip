from pathlib import Path
from policy_assistant.application import Application
from policy_assistant.web import WebServer

ROOT = Path(__file__).parent

if __name__ == "__main__":
    WebServer(Application(ROOT / "data" / "policies.json"), ROOT / "public").serve_forever()
