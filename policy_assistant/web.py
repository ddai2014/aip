from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


class PolicyHttpHandler(SimpleHTTPRequestHandler):
    """HTTP adapter. Business rules stay on the injected application object."""
    application: Any

    def __init__(self, *args: Any, static_dir: Path, application: Any, **kwargs: Any):
        self.application = application
        super().__init__(*args, directory=str(static_dir), **kwargs)

    def send_json(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(payload)))
        self.end_headers(); self.wfile.write(payload)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/health": return self.send_json(200, self.application.health())
        if path == "/api/policies": return self.send_json(200, {"policies": self.application.catalog()})
        if path == "/api/retrieval-modes": return self.send_json(200, {"modes": self.application.retrieval_modes()})
        if path == "/api/metrics":
            result = self.application.metrics()
            return self.send_json(200, result) if result else self.send_json(404, {"error": "Metrics are introduced in Week 4."})
        if path == "/api/evaluate":
            result = self.application.evaluate()
            return self.send_json(200, result) if result else self.send_json(404, {"error": "Evaluation is introduced in Week 5."})
        return super().do_GET()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/chat": return self.send_json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 20_000: return self.send_json(413, {"error": "Question must be between 1 and 20,000 bytes."})
            payload = json.loads(self.rfile.read(length))
            role = self.headers.get("X-Demo-Role", payload.get("role", "employee"))
            return self.send_json(200, self.application.chat(payload, role))
        except ValueError as error:
            return self.send_json(400, {"error": str(error)})

    def log_message(self, format: str, *args: object) -> None: return


class WebServer:
    def __init__(self, application: Any, static_dir: Path, port: int = 8000):
        def handler(*args: Any, **kwargs: Any) -> PolicyHttpHandler:
            return PolicyHttpHandler(*args, static_dir=static_dir, application=application, **kwargs)
        self.server = ThreadingHTTPServer(("127.0.0.1", port), handler)

    def serve_forever(self) -> None:
        self.server.serve_forever()
