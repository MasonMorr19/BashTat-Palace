#!/usr/bin/env python3
"""BashTat, the one app, on this computer: serves the repo folder at http://localhost:8600
and opens the browser app (explorer/index.html). Clips and your painted pictures load from
palaces/ beside it, so everything works with no internet. Standard library only.

    python tools/serve.py            (or double-click BashTat.bat)
    python tools/serve.py --port 8700 --no-browser

Only this computer can reach it (it listens on 127.0.0.1). Close the window to stop it.
"""
import argparse
import functools
import http.server
import pathlib
import socket
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = "explorer/index.html"


def free_port(start):
    """The first port from `start` that nothing else is using (8600, 8601, ...)."""
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise SystemExit(f"No free port between {start} and {start + 49}")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # no line per clip in the window
        pass


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8600)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    port = free_port(a.port)
    url = f"http://localhost:{port}/{PAGE}"
    handler = functools.partial(Quiet, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"BashTat is running at {url}\nClose this window (or press Ctrl+C) to stop it.", flush=True)
        if not a.no_browser:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
