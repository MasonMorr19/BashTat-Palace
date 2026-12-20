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
        self.assertEqual({i["palace"] for i in d["items"]}, {"bashkir", "tatar", "turkish"})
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


if __name__ == "__main__":
    unittest.main()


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
