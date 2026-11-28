"""
Python Jenkins CI/CD Demo Application (app.py)
----------------------------------------------
Zero-dependency Python HTTP service designed for Jenkins Build, Test,
and Deployment verification pipelines.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlparse

APP_NAME = "python-jenkins-demo"
APP_VERSION = "1.0.0"


def add(a: float, b: float) -> float:
    return a + b


def multiply(a: float, b: float) -> float:
    return a * b


def get_health_status() -> dict:
    return {
        "status": "UP",
        "service": APP_NAME,
        "version": APP_VERSION,
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "environment": os.environ.get("DEPLOY_ENV", "staging"),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status_code: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html: str, status_code: int = 200) -> None:
        body = html.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        # Keep CI test output clean unless verbose logging is enabled
        if os.environ.get("APP_VERBOSE", "0") == "1":
            super().log_message(format, *args)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)

        if parsed.path == "/":
            health = get_health_status()
            html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{APP_NAME} v{APP_VERSION}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px; }}
    .card {{ max-width: 560px; margin: 0 auto; background: #1e293b; border-radius: 12px; padding: 28px; border: 1px solid #334155; }}
    .badge {{ display: inline-block; padding: 4px 10px; border-radius: 999px; background: #10b981; color: #052e16; font-weight: 700; font-size: 0.85rem; }}
    code {{ background: #0f172a; padding: 2px 6px; border-radius: 4px; color: #38bdf8; }}
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">STATUS: {health['status']}</span>
    <h1>{APP_NAME}</h1>
    <p>Version: <code>{health['version']}</code> | Build: <code>#{health['build_number']}</code></p>
    <p>Environment: <code>{health['environment']}</code></p>
    <p>Endpoints: <code>/health</code> &middot; <code>/api/calc?a=10&amp;b=5</code></p>
  </div>
</body>
</html>"""
            self._send_html(html)
            return

        if parsed.path == "/health":
            self._send_json(get_health_status(), 200)
            return

        if parsed.path == "/api/calc":
            params = parse_qs(parsed.query)
            try:
                a = float(params.get("a", ["0"])[0])
                b = float(params.get("b", ["0"])[0])
            except ValueError:
                self._send_json({"error": "Parameters 'a' and 'b' must be numbers"}, 400)
                return

            self._send_json(
                {"a": a, "b": b, "sum": add(a, b), "product": multiply(a, b)},
                200,
            )
            return

        self._send_json({"error": "Not Found", "path": parsed.path}, 404)


def create_server(host: str = "127.0.0.1", port: int = 5050) -> HTTPServer:
    return HTTPServer((host, port), AppHandler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    host = os.environ.get("HOST", "0.0.0.0")
    server = create_server(host=host, port=port)
    print(f"[{APP_NAME}] Listening on http://{host}:{port} (v{APP_VERSION})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"[{APP_NAME}] Shutting down.")
        server.server_close()
