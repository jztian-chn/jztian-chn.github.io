#!/usr/bin/env python3
"""Start a local static HTTP server to preview docs/ before deploying."""

import argparse
import http.server
import socketserver
import webbrowser
from functools import partial
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview docs/ locally.")
    parser.add_argument("--port", type=int, default=8080, help="HTTP port (default: 8080).")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser automatically.")
    args = parser.parse_args()

    docs_dir = Path(__file__).resolve().parent / "docs"
    if not (docs_dir / "index.html").is_file():
        raise SystemExit("docs/index.html not found.")

    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(docs_dir))
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Serving {docs_dir} at {url} (Press Ctrl+C to stop)")

    with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
        if not args.no_browser:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
