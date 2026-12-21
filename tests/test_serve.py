"""tools/serve.py: the one BashTat app on localhost serves the page, its data and the clips."""
import pathlib
import subprocess
import sys
import time
import unittest
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import serve  # noqa: E402


class PicturesTest(unittest.TestCase):
    def test_choose_first_version_and_repaint_list(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            d = root / "palaces" / "turkish" / "pictures"
            d.mkdir(parents=True)
            for v, b in ((1, b"one"), (2, b"two")):
                (d / f"turkish-st_tr_05.v{v}.jpg").write_bytes(b)
            (d / "turkish-st_tr_05.jpg").write_bytes(b"two")
            out = serve.save_pictures({"first": {"turkish-st_tr_05": 1},
                                       "repaint": [{"id": "turkish-st_tr_05", "note": "six minarets"}]}, root)
            self.assertEqual(out, {"first": ["turkish-st_tr_05"], "repaint": 1})
            self.assertEqual((d / "turkish-st_tr_05.jpg").read_bytes(), b"one")
            self.assertEqual(json.loads((d / "index.json").read_text())["turkish-st_tr_05"]["shown"], 1)
            self.assertEqual(json.loads((root / "palaces" / "repaint.json").read_text())[0]["note"], "six minarets")
            for bad in ({"first": {"../../etc": 1}}, {"first": {"turkish-st_tr_05": 9}}, {"repaint": [{"id": "x/../y"}]}):
                with self.assertRaises(ValueError):
                    serve.save_pictures(bad, root)


class ServeTest(unittest.TestCase):
    def test_page_data_and_a_clip(self):
        port = serve.free_port(8650)
        proc = subprocess.Popen([sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(port), "--no-browser"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            proc.stdout.readline()  # "BashTat is running at ..."
            clip = next((ROOT / "palaces" / "turkish" / "audio_tr").glob("*.mp3"))
            for path in ("explorer/index.html", "explorer/data.js", "explorer/app.js",
                         "palaces/turkish/audio_tr/" + clip.name):
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/{path}", timeout=10) as r:
                    self.assertEqual(r.status, 200, path)
        finally:
            proc.terminate()
            proc.wait(5)

    def test_only_this_computer(self):
        self.assertIn('("127.0.0.1", port)', (ROOT / "tools" / "serve.py").read_text(encoding="utf-8"))

    def test_sidebar_rooms_named_like_streamlit(self):
        """The browser rooms carry the Streamlit room names, so moving between the two is easy."""
        js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
        app = (ROOT / "app" / "app.py").read_text(encoding="utf-8")
        for name in ("🗺️ Palace", "💬 Example Sentences", "🔄 Review", "🧩 Verb Lab", "🗺️ Geography"):
            self.assertIn(f'"{name}"', js)
            self.assertIn(f'"{name}"', app)


if __name__ == "__main__":
    unittest.main()
