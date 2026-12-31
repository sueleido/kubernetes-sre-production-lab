#!/usr/bin/env python3
"""Minimal SRE-ready HTTP service exposing /healthz, /readyz, and /metrics."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import time

START_TIME = time.monotonic()
REQUEST_COUNT = 0


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        global REQUEST_COUNT
        REQUEST_COUNT += 1

        if self.path == "/healthz":
            self._send(200, {"status": "alive"})
        elif self.path == "/readyz":
            self._send(200, {"status": "ready"})
        elif self.path == "/metrics":
            uptime = round(time.monotonic() - START_TIME, 2)
            body = (
                "# HELP app_requests_total Total HTTP requests\n"
                "# TYPE app_requests_total counter\n"
                f"app_requests_total {REQUEST_COUNT}\n"
                "# HELP app_uptime_seconds Service uptime in seconds\n"
                "# TYPE app_uptime_seconds gauge\n"
                f"app_uptime_seconds {uptime}\n"
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._send(200, {"service": "sre-demo-api", "env": os.getenv("APP_ENV", "dev")})

    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        return


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()
