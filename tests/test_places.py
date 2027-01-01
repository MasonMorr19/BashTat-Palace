"""🚪 Places to play (app/places): offline, sourced, and without the owner's voice."""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLACES = ROOT / "app" / "places"
sys.path.insert(0, str(ROOT / "tools"))
import serve  # noqa: E402


def public_files():
    return [f for f in PLACES.rglob("*") if f.is_file() and "local" not in f.relative_to(PLACES).parts]


def script_json(path):
    """The value of a file like `window.NAME=...`."""
    return json.loads(path.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))


class PlacesTest(unittest.TestCase):
    def test_no_recordings_in_git(self):
        sounds = [f.name for f in public_files() if f.suffix.lower() in {".mp3", ".wav", ".ogg", ".m4a", ".opus", ".webm"}]
        self.assertEqual(sounds, [])
        for f in public_files():
            self.assertNotIn("data:audio", f.read_text(encoding="utf-8"), f.name)
        ignored = subprocess.run(["git", "check-ignore", "-q", "app/places/local/voice.js"], cwd=ROOT)
        if (ROOT / ".git").exists():
            self.assertEqual(ignored.returncode, 0, "app/places/local must stay ignored")

    def test_pages_ask_nobody_else(self):
        for f in public_files():
            if f.suffix in {".html", ".js", ".css"}:
                text = f.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"""(?:src|href)=["']https?://[^"']+\.(?:js|css|woff2?|png|jpg)""", text), f.name)
                self.assertNotRegex(text, r"""(?:fetch|import|XMLHttpRequest|WebSocket|sendBeacon)\(\s*["']https?:""", f.name)
        street = (PLACES / "street" / "index.html").read_text(encoding="utf-8")
        for rule in ("default-src 'none'", "connect-src 'none'", "form-action 'none'"):
            self.assertIn(rule, street)

    def test_links_and_scripts_exist(self):
        for page in PLACES.glob("**/index.html"):
            text = page.read_text(encoding="utf-8")
            for ref in re.findall(r"""(?:src|href)=["']([^"'#?]+)""", text):
                if ref.startswith(("http", "data:")) or "local/" in ref or ref.endswith("+b.id"):
                    continue
                self.assertTrue((page.parent / ref).resolve().exists(), f"{page.relative_to(ROOT)} -> {ref}")
        for name in ("street", "tea", "levels"):
            text = (PLACES / name / "sounds.js").read_text(encoding="utf-8")
            for ref in re.findall(r'"([^"]+\.mp3)"', text):
                if "/" in ref:
                    self.assertTrue((PLACES / name / ref).resolve().is_file(), ref)

    def test_packets(self):
        packets = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((PLACES / "packets").glob("*.json"))]
        self.assertEqual(len(packets), 3)
        for p in packets:
            ids = [a["anchor_id"] for a in p["anchors"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(p["rehearsal"], {"initial_days": [0, 1, 3, 7, 14, 30], "progress_storage": "local-only"})
            self.assertEqual(p["gates"]["linguistic"], "pending")
            for a in p["anchors"]:
                self.assertTrue(a["surface"] and a["gloss_en"] and a["source"]["path"], a["anchor_id"])

    def test_tea_counts_and_sources(self):
        tea = script_json(PLACES / "tea" / "data.js")
        self.assertEqual([sum(t["v"] == v for t in tea) for v in (1, 2, 3)], [110, 84, 36])
        for t in tea:
            self.assertRegex(t["id"], r"^[a-z]{3}$")
            if t.get("t"):
                self.assertTrue(t["src"].startswith("https://"), t["name"])
        self.assertIn("CC BY-SA 4.0", (PLACES / "CREDITS.md").read_text(encoding="utf-8"))

    def test_books(self):
        for story in (PLACES / "books").glob("*/story.js"):
            s = script_json(story)
            self.assertTrue(all(a["a"] <= b["a"] for a, b in zip(s["lines"], s["lines"][1:])), story.parent.name)
            self.assertTrue((story.parent / "scenes.js").is_file())
        self.assertEqual(len(list((PLACES / "books").glob("*/story.js"))), 6)

    def test_many_files_at_once_can_wait_in_line(self):
        self.assertGreaterEqual(serve.Server.request_queue_size, 64)

    def test_voice_is_only_for_this_app(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            inside = root / "app" / "places" / "local" / "a.mp3"
            self.assertTrue(serve.own_voice(str(inside), root))
            self.assertTrue(serve.own_voice(str(root / "app" / "places" / "x" / ".." / "LOCAL" / "a.mp3"), root))
            self.assertFalse(serve.own_voice(str(root / "app" / "places" / "index.html"), root))
        folder = PLACES / "local"
        made = None
        if not folder.exists():
            folder.mkdir()
            made = folder / "test-only.mp3"
            made.write_bytes(b"x")
        name = made.name if made else next(f.name for f in folder.iterdir() if f.is_file())
        port = serve.free_port(8680)
        proc = subprocess.Popen([sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(port), "--no-browser"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            proc.stdout.readline()
            time.sleep(0.2)

            def get(path, site=None):
                req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers={"Sec-Fetch-Site": site} if site else {})
                try:
                    with urllib.request.urlopen(req, timeout=10) as r:
                        return r.status
                except urllib.error.HTTPError as e:
                    return e.code
            voice = "/app/places/local/" + name
            self.assertEqual(get(voice, "same-origin"), 200)
            for site in (None, "none", "same-site", "cross-site"):
                self.assertEqual(get(voice, site), 403, site)
            self.assertEqual(get("/app/places/index.html"), 200)
        finally:
            proc.terminate()
            proc.wait(10)
            proc.stdout.close()
            if made:
                made.unlink()
                folder.rmdir()


if __name__ == "__main__":
    unittest.main()
