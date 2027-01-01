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
import urllib.parse
import os
import re
import shutil
import http.server
import pathlib
import socket
import sys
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


PALACES = ("bashkir", "tatar", "turkish", "russian")
PID = re.compile(r"(bashkir|tatar|turkish|russian)-[A-Za-z0-9_.\-]+")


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


INBOX_COLS = ["word", "english", "place", "room", "sentence", "sentence_english", "source"]


def save_inbox(req: dict, root: pathlib.Path = ROOT) -> dict:
    """➕ Add word: append rows to inbox/<palace>.tsv. {"rows": [{"palace", "word", "english", ...}]}"""
    saved = 0
    for r in req.get("rows") or []:
        pal = str(r.get("palace", ""))
        if pal not in ("bashkir", "tatar", "turkish"):
            raise ValueError(f"bad palace {pal!r}")
        cells = [" ".join(str(r.get(c, "") or "").split())[:300] for c in INBOX_COLS]
        if not cells[0] or not cells[1]:
            raise ValueError("a word and its English meaning are needed")
        f = root / "inbox" / f"{pal}.tsv"
        f.parent.mkdir(exist_ok=True)
        new = not f.is_file() or not f.read_text(encoding="utf-8-sig").strip()
        with f.open("a", encoding="utf-8", newline="") as out:
            if new:
                out.write("\t".join(INBOX_COLS) + "\n")
            out.write("\t".join(cells) + "\n")
        saved += 1
    return {"saved": saved}


def save_text(req: dict) -> dict:
    """📚 Text hunt: keep a text in corpus/open or corpus/private and rebuild the sentences."""
    sys.path.insert(0, str(ROOT / "tools"))
    import corpus
    text = str(req.get("text", ""))
    if len(text.strip()) < 20:
        raise ValueError("the text is empty")
    dest = corpus.add(None, str(req.get("palace", "")), str(req.get("title", ""))[:120],
                      str(req.get("source", ""))[:300], str(req.get("licence", "private")),
                      str(req.get("licence", "private")), text=text)
    rep = corpus.build(quiet=True)
    pal, kind = req["palace"], req["licence"]
    return {"saved": str(dest.relative_to(ROOT)).replace("\\", "/"), "texts": rep[(pal, kind)][0],
            "sentences": rep[(pal, kind)][1]}


# ▶ buttons in the page start these helpers in their OWN visible window (so you can watch them,
# and close that window to stop). Only these names: the page can't run anything else.
JOBS = {"hunt": ("BashTat text hunt", "hunt.bat"), "import_words": ("BashTat word inbox", "import_words.bat"),
        "record": ("BashTat recording", "record_audio.bat"), "paint_all": ("BashTat painting pictures", "paint_all.bat"),
        "push": ("BashTat push to GitHub", "push_recordings.bat"), "stop_recording": ("stop", "stop_recording.bat"),
        "stop_painting": ("stop", "stop_painting.bat"), "zir": ("BashTat Zir songs", "zir.bat")}


def run_job(req: dict, root: pathlib.Path = ROOT, launch=None) -> dict:
    job = str(req.get("job", ""))
    if job not in JOBS:
        raise ValueError(f"unknown job {job!r}")
    title, bat = JOBS[job]
    if not (root / bat).is_file():
        raise ValueError(f"{bat} is missing")
    if launch is None:
        import subprocess
        if os.name != "nt":
            raise ValueError("the ▶ buttons start Windows windows: run " + bat + " yourself on this computer")
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        launch = lambda: subprocess.Popen(f'start "{title}" cmd /k "{bat}"', cwd=str(root), shell=True, env=env)  # noqa: E731
    launch()
    return {"started": bat, "window": title}


SONGS = ROOT / "songs" / "private"
SONG_TYPES = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4", ".ogg": "audio/ogg", ".flac": "audio/flac"}
PALACES = ("bashkir", "tatar", "turkish", "russian")


def private_songs(root: pathlib.Path = SONGS) -> dict:
    """🎶 Zır: songs (textbook tracks and the like) kept in songs/private/<palace>/ on this PC only.
    Each audio file may have a .txt beside it with the same name: its words and notes, shown in the room."""
    out = {}
    for pal in PALACES:
        folder = root / pal
        songs = []
        if folder.is_dir():
            for f in sorted(folder.iterdir()):
                if f.suffix.lower() in SONG_TYPES and f.is_file():
                    note = f.with_suffix(".txt")
                    songs.append({"file": f.name, "title": f.stem.replace("_", " "),
                                  "notes": note.read_text(encoding="utf-8", errors="replace") if note.is_file() else ""})
        out[pal] = songs
    return out


def song_path(path: str, root: pathlib.Path = SONGS):
    """/zir/<palace>/<file> -> the file, only a direct child of a palace folder with an audio extension."""
    parts = urllib.parse.unquote(path.split("?")[0]).split("/")
    if len(parts) != 4 or parts[1] != "zir" or parts[2] not in PALACES:
        return None
    name = parts[3]
    if not name or "/" in name or "\\" in name or ":" in name or name.startswith(".") or pathlib.Path(name).suffix.lower() not in SONG_TYPES:
        return None
    f = root / parts[2] / name
    return f if f.is_file() and f.resolve().parent == (root / parts[2]).resolve() else None


def byte_range(header, size: int):
    """"bytes=100-199" -> (100, 199), cut to the file; None means send the whole file."""
    m = re.fullmatch(r"bytes=(\d*)-(\d*)", (header or "").strip())
    if not m or not (m[1] or m[2]) or not size:
        return None
    first = int(m[1]) if m[1] else max(0, size - int(m[2]))
    last = min(int(m[2]), size - 1) if m[1] and m[2] else size - 1
    return (first, last) if first <= last else None


def private_texts() -> dict:
    out = {}
    for pal in ("bashkir", "tatar", "turkish"):
        f = ROOT / "app" / "data" / pal / "texts_private.json"
        out[pal] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {"texts": [], "sentences": []}
    return out


PRIVATE_DIRS = ("corpus/private", "songs/private", "hunt", "inbox/done", ".git")
PRIVATE_NAMES = ("texts_private.json", "repaint.json", "usage.local.js")


def private_file(local: str, raw: str, root: pathlib.Path = ROOT) -> bool:
    """True for files the page must never get as files. Compares the real path on disk, not the URL
    text, so other spellings (//, trailing dots or spaces, ::$DATA, 8.3 short names) are caught too."""
    if ":" in raw or "~" in raw or "/." in raw.replace("\\", "/"):
        return True
    real = pathlib.Path(os.path.realpath(local)).resolve()
    base = root.resolve()
    if real != base and base not in real.parents:
        return True
    rel = real.relative_to(base).as_posix().lower().rstrip(". ")
    if any(rel == d or rel.startswith(d + "/") for d in PRIVATE_DIRS):
        return True
    return rel.rsplit("/", 1)[-1].rstrip(". ") in PRIVATE_NAMES or rel.endswith("texts_private.json")


VOICE_DIR = "app/places/local"


def own_voice(local: str, root: pathlib.Path = ROOT) -> bool:
    """True for the owner's private recordings. Only this app's own pages may load them: a <script> or <audio>
    tag on another website would otherwise reach them while the app is open."""
    real = pathlib.Path(os.path.realpath(local)).resolve()
    base = root.resolve()
    if base not in real.parents:
        return False
    rel = real.relative_to(base).as_posix().lower()
    return rel == VOICE_DIR or rel.startswith(VOICE_DIR + "/")


def same_site(headers, port: int) -> bool:
    """Only this page may write or start jobs: the Host must be localhost on our port, any Origin must
    match it, and the body must be JSON (a plain form or text POST from another website is refused)."""
    ok = {f"localhost:{port}", f"127.0.0.1:{port}"}
    if headers.get("Host", "") not in ok:
        return False
    origin = headers.get("Origin")
    if origin is not None and origin not in {"http://" + h for h in ok}:
        return False
    return True


class Server(http.server.ThreadingHTTPServer):
    """Python lets only 5 connections wait in line. When a browser asks for many files at once, the sixth can be
    refused, and a page that misses one script stays half loaded."""
    request_queue_size = 128


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # no line per clip in the window
        pass

    def refused(self) -> bool:
        """Every read checks the Host too (stops DNS rebinding), and private files are never served as files."""
        if not same_site(self.headers, self.server.server_address[1]):
            self.send_error(403)
            return True
        raw = urllib.parse.unquote(self.path.split("?")[0].split("#")[0])
        if private_file(self.translate_path(self.path), raw):
            self.send_error(404)
            return True
        if own_voice(self.translate_path(self.path)) and self.headers.get("Sec-Fetch-Site") != "same-origin":
            self.send_error(403)
            return True
        return False

    def do_HEAD(self):
        if self.refused():
            return
        return super().do_HEAD()

    def do_GET(self):
        if self.refused():
            return
        if self.path == "/usage-local":
            if self.headers.get("X-BashTat-Usage") != "1":
                return self.send_error(403)
            source = ROOT / "explorer/usage.local.js"
            pack = {}
            if source.is_file():
                from build_usage import PREFIX
                text = source.read_text(encoding="utf-8").strip()
                if text.startswith(PREFIX) and text.endswith(";"):
                    pack = json.loads(text[len(PREFIX):-1])
            body = json.dumps(pack, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/zir-list":  # private songs are listed here, never baked into the page
            body = json.dumps(private_songs(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.startswith("/zir/"):
            f = song_path(self.path)
            if f is None:
                return self.send_error(404)
            body = f.read_bytes()
            part = byte_range(self.headers.get("Range"), len(body))
            self.send_response(206 if part else 200)
            if part:  # the browser asks for a part when you jump or loop inside a song
                self.send_header("Content-Range", f"bytes {part[0]}-{part[1]}/{len(body)}")
                body = body[part[0]:part[1] + 1]
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Type", SONG_TYPES[f.suffix.lower()])
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/texts-private":  # private texts are read here, never baked into the page
            body = json.dumps(private_texts(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    def do_POST(self):
        if self.path not in ("/pictures", "/inbox", "/corpus", "/run"):
            return self.send_error(404)
        if not same_site(self.headers, self.server.server_address[1]) or \
                self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self.send_error(403, "only the BashTat page on this computer may do that")
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > (40_000_000 if self.path == "/corpus" else 200_000):  # a whole book is fine
                raise ValueError("too big")
            req = json.loads(self.rfile.read(n) or b"{}")
            out, code = ({"/pictures": save_pictures, "/inbox": save_inbox, "/corpus": save_text, "/run": run_job}[self.path](req)), 200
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
    with Server(("127.0.0.1", port), handler) as httpd:
        print(f"BashTat is running at {url}\nClose this window (or press Ctrl+C) to stop it.", flush=True)
        if not a.no_browser:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
