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
