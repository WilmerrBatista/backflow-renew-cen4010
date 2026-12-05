"""Small HTTP adapter with bounded input and same-origin mutation checks."""

import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import urllib.parse

from .domain import APIError


def make_handler(service, ai, public_directory):
    public_directory = Path(public_directory).resolve()

    class Handler(SimpleHTTPRequestHandler):
        server_version = "BackflowRenew/1.0"

        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(public_directory), **kwargs)

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            super().end_headers()

        def log_message(self, fmt, *args):
            # Do not log notice text or reviewer-entered data.
            pass

        def _json(self, payload, status=200):
            encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _error(self, error):
            self._json({"error": error.message, "code": error.code}, error.status)

        def _check_host(self):
            host = urllib.parse.urlsplit("//" + self.headers.get("Host", "")).hostname
            if host not in ("127.0.0.1", "localhost", "::1"):
                raise APIError(403, "HOST_REJECTED", "Use the local application address.")

        def _body(self):
            self._check_host()
            origin = self.headers.get("Origin")
            if origin and origin != "http://" + self.headers.get("Host", ""):
                raise APIError(403, "ORIGIN_REJECTED", "Cross-origin changes are not allowed.")
            if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
                raise APIError(415, "JSON_REQUIRED", "Send application/json.")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                raise APIError(400, "INVALID_JSON", "Content length is invalid.") from None
            if not 0 < length <= 65536:
                raise APIError(413, "INPUT_TOO_LARGE", "JSON input must be between 1 and 65536 bytes.")
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError, UnicodeError):
                raise APIError(400, "INVALID_JSON", "Request body must contain valid JSON.") from None
            if not isinstance(body, dict):
                raise APIError(400, "INVALID_JSON", "Request body must be a JSON object.")
            return body

        def do_GET(self):
            try:
                self._check_host()
                path = urllib.parse.urlsplit(self.path).path
                if path == "/api/health":
                    return self._json({"status": "ok", "database": "ok", "ai": ai.health()})
                if path == "/api/jobs":
                    return self._json({"jobs": service.list_jobs()})
                if path == "/api/notices":
                    return self._json({"drafts": service.list_drafts()})
                if path == "/api/checklists":
                    return self._json({"checklists": service.list_checklists()})
                match = re.fullmatch(r"/api/jobs/([a-f0-9]{32})(/summary)?", path)
                if match:
                    if match[2]:
                        return self._json(service.summary(match[1]))
                    job = service.get_job(match[1])
                    return self._json({"job": job, "checklist": service.get_checklist(job["utility"])})
                if path.startswith("/api/"):
                    raise APIError(404, "NOT_FOUND", "API endpoint was not found.")
                # Canonical path stays within public/. No directory listing, source, DB or symlink escapes.
                target = (public_directory / urllib.parse.unquote(path).lstrip("/")).resolve()
                if not target.is_relative_to(public_directory):
                    raise APIError(403, "PATH_REJECTED", "This path is not available.")
                if target.is_dir() and not (target / "index.html").is_file():
                    raise APIError(404, "NOT_FOUND", "Page was not found.")
                return super().do_GET()
            except APIError as error:
                self._error(error)

        def do_POST(self):
            try:
                body = self._body()
                path = urllib.parse.urlsplit(self.path).path
                if path == "/api/checklists":
                    return self._json(service.create_checklist(body), 201)
                if path == "/api/notices/extract":
                    return self._json({"draft": service.create_draft(body, ai.extract(body))}, 201)
                if path == "/api/notices/manual":
                    return self._json({"draft": service.create_draft(body)}, 201)
                match = re.fullmatch(r"/api/notices/([a-f0-9]{32})/(approve|reject)", path)
                if match:
                    if match[2] == "approve":
                        job, draft = service.approve(match[1], body)
                        return self._json({"job": job, "draft": draft}, 201)
                    return self._json({"draft": service.reject(match[1], body)})
                match = re.fullmatch(r"/api/jobs/([a-f0-9]{32})/transition", path)
                if match:
                    return self._json({"job": service.transition(match[1], body)})
                raise APIError(404, "NOT_FOUND", "API endpoint was not found.")
            except APIError as error:
                self._error(error)
            except Exception:
                # Do not expose database paths, model input, stack traces or secrets.
                self._json({"error": "The operation failed. Refresh and try again.", "code": "INTERNAL_ERROR"}, 500)

    return Handler


def create_server(service, ai, public_directory, port=8765):
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(service, ai, public_directory))
