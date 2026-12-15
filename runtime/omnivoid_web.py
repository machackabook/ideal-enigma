#!/usr/bin/env python3
"""Loopback-only drag-and-drop interface for OmniVoid."""
import argparse
import json
import os
import pathlib
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from runtime.omnivoid import OmniVoid, OmniVoidError, StreamReader, MAX_ARCHIVE_BYTES

class OmniVoidHandler(BaseHTTPRequestHandler):
    server_version = "OmniVoid/1.0"

    def log_message(self, format_string, *args):
        return

    def send_body(self, status, body, content_type="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        headers = {
            "Content-Type": content_type,
            "Content-Length": str(len(body)),
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=(), bluetooth=()",
        }
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        allowed_hosts = {
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        }
        if self.headers.get("Host", "") not in allowed_hosts:
            self.send_body(403, {"error": "Host rejected"})
            return False
        origin = self.headers.get("Origin")
        if origin and origin not in {f"http://{host}" for host in allowed_hosts}:
            self.send_body(403, {"error": "Origin rejected"})
            return False
        expected = "Bearer " + self.server.token
        if not secrets.compare_digest(self.headers.get("Authorization", ""), expected):
            self.send_body(401, {"error": "Local token required"})
            return False
        return True

    def read_json(self, maximum=65536):
        if self.headers.get("Transfer-Encoding"):
            raise OmniVoidError("Transfer-Encoding is not accepted on this local API")
        length = int(self.headers.get("Content-Length", "0"))
        if length < 1 or length > maximum:
            raise OmniVoidError(f"Request body must be between 1 and {maximum} bytes")
        raw = self.rfile.read(length)
        if len(raw) != length:
            raise OmniVoidError("Request body ended before Content-Length")
        return json.loads(raw)

    def do_GET(self):
        route = urlsplit(self.path).path
        if route == "/":
            self.send_body(200, (ROOT / "runtime/omnivoid_ui.html").read_bytes(), "text/html; charset=utf-8")
            return
        if route == "/app.js":
            self.send_body(200, (ROOT / "runtime/omnivoid_ui.js").read_bytes(), "text/javascript; charset=utf-8")
            return
        if route == "/api/apps":
            if not self.authorized():
                return
            with self.server.engine.lock:
                apps = self.server.engine.list_apps()
            self.send_body(200, apps)
            return
        self.send_body(404, {"error": "Not found"})

    def do_POST(self):
        if not self.authorized():
            return
        route = urlsplit(self.path).path
        engine = self.server.engine
        try:
            with engine.lock:
                if route == "/api/absorb":
                    if self.headers.get("Transfer-Encoding"):
                        raise OmniVoidError("Chunked transfer encoding is not accepted; use a Content-Length upload")
                    length = int(self.headers.get("Content-Length", "0"))
                    if length < 1 or length > MAX_ARCHIVE_BYTES:
                        raise OmniVoidError(f"ZIP upload must be between 1 and {MAX_ARCHIVE_BYTES} bytes")
                    app_name = self.headers.get("X-App-Name", "absorbed-application")
                    result = engine.absorb_stream(StreamReader(self.rfile, length), length, app_name)
                    self.send_body(201, result)
                    return
                if route == "/api/alias":
                    payload = self.read_json()
                    result = engine.add_alias(payload.get("alias", ""), payload.get("app_id", ""),
                                              payload.get("capability", ""))
                    self.send_body(200, result)
                    return
                if route == "/api/trust":
                    payload = self.read_json()
                    result = engine.trust_app(payload.get("app_id", ""), payload.get("sha256", ""))
                    self.send_body(200, result)
                    return
                if route == "/api/call":
                    payload = self.read_json()
                    result = engine.call_alias(payload.get("alias", ""), payload.get("args", []),
                                               payload.get("timeout", 60))
                    self.send_body(200, result)
                    return
                self.send_body(404, {"error": "Not found"})
        except ValueError as error:
            self.send_body(400, {"error": str(error)[:500]})
        except OSError as error:
            self.send_body(500, {"error": "Storage or transport failure: " + type(error).__name__})

def main(argv=None):
    parser = argparse.ArgumentParser(prog="omni serve", description="Start the local OmniVoid Absorb Void panel")
    parser.add_argument("--root", default=os.environ.get("OMNIVOID_HOME", str(pathlib.Path.home() / "Æ/omnivoid")))
    parser.add_argument("--port", type=int, default=6081)
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root).expanduser().resolve()
    state = root / "state"
    state.mkdir(parents=True, exist_ok=True)
    token_path = state / "web-token"
    if not token_path.exists():
        token_path.write_text(secrets.token_urlsafe(32), encoding="utf-8")
        token_path.chmod(0o600)
    token = token_path.read_text(encoding="utf-8").strip()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), OmniVoidHandler)
    server.root = root
    server.token = token
    server.engine = OmniVoid(root)
    print(f"OMNIVOID ABSORB VOID http://127.0.0.1:{args.port}")
    print(f"Local token file: {token_path}")
    print("Loopback only. Imported applications are never executed during absorption.")
    try:
        server.serve_forever()
    finally:
        server.server_close()

if __name__ == "__main__":
    raise SystemExit(main())
