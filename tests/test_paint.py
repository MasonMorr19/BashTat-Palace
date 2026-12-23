"""Paint app: prompts are current and the page and painter plumbing work with a fake painter."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "paint"))
import make_prompts  # noqa: E402
import paint  # noqa: E402


class TestPaint(unittest.TestCase):
    def test_prompts_current_and_peaceful(self):
        d = make_prompts.build()
        self.assertEqual(json.loads(make_prompts.OUT.read_text(encoding="utf-8")), d)
        self.assertEqual({i["palace"] for i in d["items"]}, {"bashkir", "tatar", "turkish", "russian"})
        self.assertEqual(len({i["id"] for i in d["items"]}), len(d["items"]))
        self.assertIn("no text", d["style"])
        self.assertIn("weapons", d["negative"])

    def test_paint_saves_picture_and_again_changes_seed(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            old_root, old_p = paint.ROOT, dict(paint._painters)
            paint.ROOT = Path(tmp)
            seeds = []
            paint._painters["laptop"] = lambda p, n, s: (seeds.append(s), Image.new("RGB", (8, 8)))[1]
            try:
                item = {"id": "turkish-x", "palace": "turkish", "seed": 5, "title": "X"}
                paint.paint(item, "a bridge", "laptop", False, "style", "neg")
                rec = paint.paint(item, "a bridge at dusk", "laptop", True, "style", "neg")
                self.assertEqual(seeds, [5, 6])
                self.assertEqual(rec["prompt"], "a bridge at dusk")
                self.assertTrue((Path(tmp) / "palaces/turkish/pictures/turkish-x.jpg").is_file())
                self.assertIn("a bridge at dusk", paint.page({"style": "s", "items": [item | {"kind": "pook", "prompt": "p"}]}))
            finally:
                paint.ROOT = old_root
                paint._painters.clear()
                paint._painters.update(old_p)

    def test_three_passes_keep_every_version_and_run_once(self):
        import paint_all
        from unittest import mock
        from PIL import Image
        items = json.loads(paint.PROMPTS.read_text(encoding="utf-8"))["items"]
        # --only matches part of an id, so take one that is not the start of another picture's id
        item = next(i for i in items if i["palace"] == "russian" and sum(i["id"] in x["id"] for x in items) == 1)
        calls = []

        def redraw(img, prompt, seed, size):
            calls.append((seed - item["seed"], size))
            return Image.new("RGB", (size, size))
        fakes = {"local": lambda p, n, s: Image.new("RGB", (512, 512)), "refine": redraw}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paint, "ROOT", Path(tmp)), \
                mock.patch.object(paint_all, "STOP", Path(tmp) / "palaces" / "STOP_PAINT"), \
                mock.patch.dict(paint._painters, fakes):
            (Path(tmp) / "palaces").mkdir()
            args = ["--only", item["id"], "--limit", "1"]
            paint_all.main(args)                       # pass 1 only
            paint_all.main(args + ["--passes", "3"])   # a made picture gets passes 2 and 3
            self.assertEqual(calls, [(1, 512), (2, 768)])
            d = paint.pic_dir("russian")
            self.assertEqual([f.name for f in paint.versions("russian", item["id"])],
                             [f"{item['id']}.v{n}.jpg" for n in (1, 2, 3)])
            self.assertEqual((d / f"{item['id']}.jpg").read_bytes(), (d / f"{item['id']}.v3.jpg").read_bytes())
            rec = paint.read_index("russian")[item["id"]]
            self.assertEqual((rec["shown"], rec["passes"], [x["v"] for x in rec["versions"]]), (3, 3, [1, 2, 3]))

    def test_painter_uses_the_graphics_card_only_when_there_is_one(self):
        import os
        from types import SimpleNamespace as NS
        from unittest import mock
        card, none = (NS(cuda=NS(is_available=lambda ok=ok: ok)) for ok in (True, False))
        with mock.patch.dict(os.environ):
            os.environ.pop("BASHTAT_PAINT_DEVICE", None)
            self.assertEqual(paint.local_device(card), "cuda")
            self.assertEqual(paint.local_device(none), "cpu")
            os.environ["BASHTAT_PAINT_DEVICE"] = "cpu"
            self.assertEqual(paint.local_device(card), "cpu")
            os.environ["BASHTAT_PAINT_DEVICE"] = "cuda"
            self.assertRaises(RuntimeError, paint.local_device, none)
            os.environ["BASHTAT_PAINT_DEVICE"] = "gpu"
            self.assertRaises(ValueError, paint.local_device, card)


class TestPaintAll(unittest.TestCase):
    def test_paints_only_missing_and_stops(self):
        import paint_all
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            old_root, old_stop = paint.ROOT, paint_all.STOP
            paint.ROOT, paint_all.STOP = Path(tmp), Path(tmp) / "palaces" / "STOP_PAINT"
            made = []
            paint._painters["local"] = lambda p, n, s: (made.append(p), Image.new("RGB", (8, 8)))[1]
            try:
                (Path(tmp) / "palaces/tatar/pictures").mkdir(parents=True)
                (Path(tmp) / "palaces/tatar/pictures/tatar-st_kul_sharif.jpg").write_bytes(b"x")
                items = json.loads(paint.PROMPTS.read_text(encoding="utf-8"))["items"]
                left = paint_all.todo(items, "tatar")
                self.assertNotIn("tatar-st_kul_sharif", [i["id"] for i in left])
                self.assertEqual(len(left), sum(i["palace"] == "tatar" for i in items) - 1)
                paint_all.main(["--palace", "tatar", "--limit", "2"])
                self.assertEqual(len(made), 2)
                self.assertEqual(len(paint_all.todo(items, "tatar")), len(left) - 2)
                page = (Path(tmp) / paint_all.LIVE).read_text(encoding="utf-8")
                self.assertIn("Done: all 2 pictures painted.", page)
                self.assertEqual(page.count("<figure>"), 3)
                live = paint_all.live_page(items, left[0], "1 of 9 done").read_text(encoding="utf-8")
                self.assertIn("Painting now: " + left[0]["title"].replace("'", "&#x27;"), live)
                self.assertIn('http-equiv="refresh"', live)
            finally:
                paint.ROOT, paint_all.STOP = old_root, old_stop
                paint._painters.clear()

    def test_walk_shows_pictures(self):
        app = (ROOT / "app" / "app.py").read_text(encoding="utf-8")
        self.assertIn('show_picture(station.get("id", selected_locus)', app)
        self.assertIn("show_picture(f\"pk-{x['id']}-", app)
        js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
        self.assertIn('h += picture(p, s.id);', js)


class TestVersions(unittest.TestCase):
    def test_every_paint_is_kept_and_can_be_chosen(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            old_root = paint.ROOT
            paint.ROOT = Path(tmp)
            steps_seen = []

            def fake(p, n, s, steps=1, on_step=None):
                for i in range(steps):
                    on_step and on_step(i + 1, steps, Image.new("RGB", (4, 4), (i * 60, 0, 0)))
                    steps_seen.append(paint._progress.get("tatar-x", {}).get("step"))
                return Image.new("RGB", (8, 8), (s % 255, 0, 0))
            paint._painters["local"] = fake
            try:
                d = Path(tmp) / "palaces/tatar/pictures"
                d.mkdir(parents=True)
                Image.new("RGB", (8, 8)).save(d / "tatar-x.jpg")  # made before versions existed
                paint.write_index("tatar", {"tatar-x": {"prompt": "old", "seed": 5}})
                item = {"id": "tatar-x", "palace": "tatar", "seed": 5, "title": "X"}
                rec = paint.paint(item, "a mosque", "local", True, "s", "n", steps=4)
                self.assertEqual(steps_seen, [1, 2, 3, 4])
                self.assertNotIn("tatar-x", paint._progress)
                self.assertEqual([f.name for f in paint.versions("tatar", "tatar-x")], ["tatar-x.v1.jpg", "tatar-x.v2.jpg"])
                self.assertEqual(rec["shown"], 2)
                self.assertEqual([v["v"] for v in rec["versions"]], [1, 2])
                rec = paint.paint(item, "a mosque at dawn", "local", True, "s", "n")
                self.assertEqual(rec["shown"], 3)
                paint.choose(item, 1)
                self.assertEqual((d / "tatar-x.jpg").read_bytes(), (d / "tatar-x.v1.jpg").read_bytes())
                self.assertEqual(paint.read_index("tatar")["tatar-x"]["shown"], 1)
                self.assertIn('data-v="3"', paint.page({"style": "s", "items": [item | {"kind": "station", "prompt": "p"}]}))
            finally:
                paint.ROOT = old_root
                paint._painters.clear()

    def test_walk_rotates_versions(self):
        self.assertIn("Other version", (ROOT / "app" / "app.py").read_text(encoding="utf-8"))
        self.assertIn("function rotate(btn)", (ROOT / "explorer" / "app.js").read_text(encoding="utf-8"))

    def test_only_paints_ids_with_that_start(self):
        import paint_all
        from unittest import mock
        items = json.loads(paint.PROMPTS.read_text(encoding="utf-8"))["items"]
        first = next(i for i in items if i["palace"] == "russian")["id"]
        painted = []
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(paint, "ROOT", Path(tmp)), \
                mock.patch.object(paint_all, "STOP", Path(tmp) / "palaces" / "STOP_PAINT"), \
                mock.patch.object(paint, "paint", lambda it, *a, **k: painted.append(it["id"])):
            (Path(tmp) / "palaces").mkdir()
            paint_all.main(["--only", first, "--limit", "3"])
        self.assertTrue(painted)
        self.assertTrue(all(p.startswith(first) for p in painted))


if __name__ == "__main__":
    unittest.main()
