"""tools/serve.py: the one BashTat app on localhost serves the page, its data and the clips."""
import pathlib
import subprocess
import sys
import time
import unittest
import urllib.error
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


class RunJobTest(unittest.TestCase):
    """The ▶ buttons may start only the listed helper .bat files."""

    def test_only_known_jobs_start(self):
        started = []
        for bad in ("del", "../x", "", "hunt.bat"):
            with self.assertRaises(ValueError):
                serve.run_job({"job": bad}, launch=lambda: started.append(1))
        self.assertEqual(started, [])
        out = serve.run_job({"job": "hunt"}, launch=lambda: started.append(1))
        self.assertEqual(out["started"], "hunt.bat")
        self.assertEqual(len(started), 1)

    def test_every_job_bat_exists(self):
        for job, (title, bat) in serve.JOBS.items():
            self.assertTrue((ROOT / bat).exists(), bat)


class OtherSitesTest(unittest.TestCase):
    """Another website open in the browser must not save, start jobs or read private texts."""

    def test_same_site_rule(self):
        ok = {"Host": "localhost:8600", "Origin": "http://localhost:8600"}
        self.assertTrue(serve.same_site(ok, 8600))
        self.assertTrue(serve.same_site({"Host": "127.0.0.1:8600"}, 8600))
        self.assertFalse(serve.same_site({"Host": "localhost:8600", "Origin": "https://example.com"}, 8600))
        self.assertFalse(serve.same_site({"Host": "evil.example:8600"}, 8600))
        self.assertFalse(serve.same_site({"Host": "localhost:8601"}, 8600))

    def test_live_server_refuses_other_sites(self):
        port = serve.free_port(8670)
        proc = subprocess.Popen([sys.executable, str(ROOT / "tools" / "serve.py"), "--port", str(port), "--no-browser"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            proc.stdout.readline()
            url = f"http://127.0.0.1:{port}/run"

            def post(headers):
                req = urllib.request.Request(url, data=b'{"job": "nothing"}', headers=headers, method="POST")
                try:
                    with urllib.request.urlopen(req, timeout=10) as r:
                        return r.status
                except urllib.error.HTTPError as e:
                    return e.code
            self.assertEqual(post({"Content-Type": "text/plain", "Origin": "https://example.com"}), 403)
            self.assertEqual(post({"Content-Type": "application/json", "Origin": "https://example.com"}), 403)
            self.assertEqual(post({"Content-Type": "text/plain"}), 403)
            self.assertEqual(post({"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"}), 400)  # reached run_job: unknown job
            req = urllib.request.Request(f"http://127.0.0.1:{port}/texts-private", headers={"Host": "evil.example"})
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(req, timeout=10)
            base = f"http://127.0.0.1:{port}"
            for path in ("/explorer/usage.local.js", "/usage-local"):
                with self.assertRaises(urllib.error.HTTPError):
                    urllib.request.urlopen(base + path, timeout=10)
            local = urllib.request.Request(base + "/usage-local", headers={"X-BashTat-Usage": "1"})
            with urllib.request.urlopen(local, timeout=10) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers["Cache-Control"], "no-store")
            for path in ("corpus/open/README.md", "explorer/index.html"):  # any file, with another site's Host
                req = urllib.request.Request(f"http://127.0.0.1:{port}/{path}", headers={"Host": "evil.test"})
                with self.assertRaises(urllib.error.HTTPError):
                    urllib.request.urlopen(req, timeout=10)
            for path in ("corpus/private/x.md", "app/data/tatar/texts_private.json", ".git/config",
                         "hunt/tatar-unknown.tsv", "corpus/%70rivate/x.md", "corpus//private/x.md",
                         "app/data/tatar/texts_private.json.", "app/data/tatar/texts_private.json%20",
                         "app/data/tatar/texts_private.json::$DATA", "app/data/tatar/TEXTS_~1.JSO",
                         "palaces//repaint.json"):  # private files: never as files
                with self.assertRaises(urllib.error.HTTPError, msg=path) as cm:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/{path}", timeout=10)
                self.assertEqual(cm.exception.code, 404, path)
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/corpus/open/README.md", timeout=10) as r:
                self.assertEqual(r.status, 200)
        finally:
            proc.terminate()
            proc.wait(5)


if __name__ == "__main__":
    unittest.main()


class ZirTest(unittest.TestCase):
    """🎶 Zır: private songs are listed and played only from songs/private/<palace>/."""

    def test_list_and_path(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            (root / "tatar").mkdir()
            (root / "tatar" / "Song_1.mp3").write_bytes(b"ID3")
            (root / "tatar" / "Song_1.txt").write_text("җыр, кояш", encoding="utf-8")
            (root / "tatar" / "notes.txt").write_text("not a song", encoding="utf-8")
            (root / "secret.mp3").write_bytes(b"ID3")
            songs = serve.private_songs(root)
            self.assertEqual(songs["tatar"], [{"file": "Song_1.mp3", "title": "Song 1", "notes": "җыр, кояш"}])
            self.assertEqual(songs["bashkir"], [])
            self.assertEqual(serve.song_path("/zir/tatar/Song_1.mp3", root), root / "tatar" / "Song_1.mp3")
            for bad in ("/zir/tatar/Song_1.txt", "/zir/tatar/../secret.mp3", "/zir/tatar/%2e%2e%2fsecret.mp3",
                        "/zir/chinese/Song_1.mp3", "/zir/tatar/missing.mp3", "/zir/tatar/a/b.mp3", "/zir/tatar/.mp3"):
                self.assertIsNone(serve.song_path(bad, root), bad)

    def test_jump_inside_a_song(self):
        for header, want in (("bytes=0-", (0, 99)), ("bytes=10-19", (10, 19)), ("bytes=90-500", (90, 99)), ("bytes=-5", (95, 99)),
                             (None, None), ("bytes=-", None), ("bytes=200-", None), ("bytes=1-2,5-6", None)):
            self.assertEqual(serve.byte_range(header, 100), want, header)

    def test_open_folder_only_for_the_four_minds(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            opened = []
            serve.open_songs({"palace": "tatar"}, pathlib.Path(t), opened.append)
            self.assertEqual(opened, [str(pathlib.Path(t) / "tatar")])
            for bad in ({"palace": "../.."}, {"palace": "chinese"}, {}):
                with self.assertRaises(ValueError):
                    serve.open_songs(bad, pathlib.Path(t), opened.append)
            self.assertEqual(len(opened), 1)

    def test_folder_is_private(self):
        self.assertTrue(serve.private_file(str(serve.ROOT / "songs" / "private" / "tatar" / "a.mp3"), "/songs/private/tatar/a.mp3"))
        self.assertIn("songs/private/", (serve.ROOT / ".gitignore").read_text(encoding="utf-8"))
