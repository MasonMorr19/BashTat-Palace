#!/usr/bin/env python3
"""BashTat, the one app, on this computer: serves the repo folder at http://localhost:8600
and opens the browser app (explorer/index.html). Clips and your painted pictures load from
palaces/ beside it, so everything works with no internet. Standard library only.

    python tools/serve.py            (or double-click BashTat.bat)
    python tools/serve.py --port 8700 --no-browser

Only this computer can reach it (it listens on 127.0.0.1). Close the window to stop it.

Settings > Pictures saves here (POST /pictures): the version you pick is copied to <id>.jpg,
so it is the first picture everywhere, and the repaint list goes to palaces/repaint.json,
which paint_all.bat paints first.
"""
import argparse
import functools
import json
import re
import shutil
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


PALACES = ("bashkir", "tatar", "turkish")
PID = re.compile(r"(bashkir|tatar|turkish)-[A-Za-z0-9_.\-]+")


def save_pictures(req: dict, root: pathlib.Path = ROOT) -> dict:
    """Apply Settings > Pictures: {"first": {id: version}, "repaint": [{"id", "note"}]}."""
    done = {"first": [], "repaint": 0}
    for pid, v in (req.get("first") or {}).items():
        if not PID.fullmatch(pid) or not isinstance(v, int) or v < 1:
            raise ValueError(f"bad picture {pid!r} {v!r}")
        pal = pid.split("-", 1)[0]
        d = root / "palaces" / pal / "pictures"
        src = d / f"{pid}.v{v}.jpg"
        if not src.is_file():
            raise ValueError(f"{pid} has no version {v}")
        shutil.copyfile(src, d / f"{pid}.jpg")
        f = d / "index.json"
        idx = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
        idx.setdefault(pid, {})["shown"] = v
        f.write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        done["first"].append(pid)
    if "repaint" in req:
        rows = []
        for r in req["repaint"] or []:
            if not PID.fullmatch(str(r.get("id", ""))):
                raise ValueError(f"bad picture {r!r}")
            rows.append({"id": r["id"], "note": str(r.get("note", ""))[:300]})
        (root / "palaces" / "repaint.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        done["repaint"] = len(rows)
    return done


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # no line per clip in the window
        pass

    def do_POST(self):
        if self.path != "/pictures":
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 200_000:
                raise ValueError("too big")
            out, code = save_pictures(json.loads(self.rfile.read(n) or b"{}")), 200
        except (ValueError, json.JSONDecodeError) as e:
            out, code = {"error": str(e)}, 400
        body = json.dumps(out).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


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
