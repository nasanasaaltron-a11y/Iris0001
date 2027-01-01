"""Start IRIS locally with python iris.py. Requires Python 3.10 or newer."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import webbrowser
from urllib.parse import urlsplit

from .assistant import ModelError
from .storage import initialize, ready
from .workspace import run

ASSETS = {"/": ("index.html", "text/html"), "/app.css": ("app.css", "text/css"),
          "/app.js": ("app.js", "text/javascript"), "/iris.svg": ("iris.svg", "image/svg+xml")}
UI = Path(__file__).resolve().parent.parent / "frontend"
MAX_REQUEST = 650000


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        # Do not record private URLs or raw user content.
        pass

    def send_data(self, status, content, kind="application/json"):
        data = content if isinstance(content, bytes) else json.dumps(content).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; object-src 'none'; frame-ancestors 'none'; "
                         "base-uri 'none'; form-action 'self'; connect-src 'self'")
        self.end_headers()
        self.wfile.write(data)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (self.headers.get("Host") == host
                and self.headers.get("Origin") in (None, "http://" + host)
                and self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin"))

    def do_GET(self):
        if not self.allowed():
            return self.send_data(403, {"error": "Open the local IRIS address directly."})
        path = urlsplit(self.path).path
        if path == "/api/health":
            database_ok = ready(self.server.database)
            frontend_ok = all((UI / name).is_file() for name, _ in ASSETS.values())
            ok = database_ok and frontend_ok
            return self.send_data(200 if ok else 503, {
                "status": "ok" if ok else "unavailable",
                "database": database_ok, "frontend": frontend_ok,
            })
        asset = ASSETS.get(path)
        if not asset:
            return self.send_data(404, {"error": "Unknown path."})
        self.send_data(200, (UI / asset[0]).read_bytes(), asset[1])

    def do_POST(self):
        if not self.allowed() or self.headers.get("X-IRIS") != "local":
            return self.send_data(403, {"error": "Local requests only."})
        if self.path != "/api":
            return self.send_data(404, {"error": "Unknown path."})
        if self.headers.get_content_type() != "application/json":
            return self.send_data(415, {"error": "Expected JSON."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_REQUEST:
                return self.send_data(413, {"error": "Request is empty or too large."})
            req = json.loads(self.rfile.read(length))
            result = run(self.server.database, req)
        except ModelError as exc:
            return self.send_data(503, {"error": str(exc)})
        except (UnicodeError, json.JSONDecodeError, RecursionError):
            return self.send_data(400, {"error": "Invalid encoding or nested input."})
        except ValueError as exc:
            return self.send_data(400, {"error": str(exc)})
        except Exception:
            return self.send_data(500, {"error": "Local request failed. Check the data directory and retry."})
        self.send_data(200, result)


def make_server(database, port=0):
    initialize(database)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.database = database
    return server


def main():
    base = Path(os.environ["LOCALAPPDATA"]) / "IRIS" if os.environ.get("LOCALAPPDATA") else Path.home() / ".iris"
    parser = argparse.ArgumentParser(description="IRIS personal workspace")
    parser.add_argument("--port", default=8765, type=int)
    parser.add_argument("--data-dir", type=Path, default=base)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    try:
        server = make_server(args.data_dir / "iris.db", args.port)
    except OSError as exc:
        raise SystemExit(f"Could not start IRIS: {exc}. Check storage and port availability.") from exc
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    with server:
        address = f"http://127.0.0.1:{server.server_port}/"
        print(f"IRIS  |  {address}\nData  |  {server.database}\nPress Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
