"""Lightweight standard-library HTTP server for Vendor Risk Auditor Motion Studio."""

import http.server
import socketserver
import threading
import webbrowser
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8090
SRC_DIR = Path(__file__).resolve().parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static files from src/ with UTF-8 defaults and quiet logging."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SRC_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def main() -> None:
    url = f"http://{HOST}:{PORT}/vendor_risk_auditor_flow.html"
    print(f"[INFO] Serving Motion Studio at {url} (Ctrl+C to stop)")

    with ReusableTCPServer((HOST, PORT), QuietHandler) as httpd:
        threading.Timer(0.35, webbrowser.open, args=[url]).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[INFO] Shutting down Motion Studio server.")


if __name__ == "__main__":
    main()
