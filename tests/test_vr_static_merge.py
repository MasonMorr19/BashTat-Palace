"""The VR world joins still parts, so a headset has far fewer pieces to draw."""
import re
import shutil
import subprocess
import unittest
from pathlib import Path

VR = Path(__file__).resolve().parents[1] / "app/vr-expanding-world"


def read(name):
    return (VR / name).read_text(encoding="utf-8")


class StaticMerge(unittest.TestCase):
    def test_loaded_before_the_builders_and_saved_offline(self):
        page = read("index.html")
        self.assertLess(page.index("static-merge.js"), page.index("living-scenes.js"))
        self.assertIn('"./static-merge.js"', read("sw.js"))

    def test_offline_page_expects_the_current_cache(self):
        name = re.search(r'CACHE="([^"]+)"', read("sw.js"))[1]
        self.assertIn(f"EXPECTED='{name}'", read("offline-cache.js"))

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_render_state_guard_behavior(self):
        script = Path(__file__).with_name("test_vr_static_merge_behavior.cjs")
        run = subprocess.run(["node", "--test", str(script)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_moving_parts_are_left_out(self):
        for name, kept in {
            "interior-world.js": "keep:[r.lamp]",
            "living-scenes.js": "keep:[visual.puck]",
            "tour-bus.js": "keep:[screen,...doors.map(d=>d.g)]",
            "day-cycle.js": "keep:[shadow,disk,...lamps.flatMap(l=>[l.bulb,l.pool])]",
            "sensory-trail.js": "keep:[...birds,rain,",
        }.items():
            with self.subTest(name):
                self.assertIn(kept, read(name))


if __name__ == "__main__":
    unittest.main()
