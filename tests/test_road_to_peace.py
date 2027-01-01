"""The Road to Peace: its lessons match the net, its voices exist, and its door to the palace rooms is right."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VR = ROOT / "app" / "vr-expanding-world"
ROAD = VR / "road-to-peace"
ROOM = re.compile(r"\['([a-z0-9_-]*)',(\d)\]")


def rooms_in(path):
    text = path.read_text(encoding="utf-8").split("const ROOMS=", 1)[1].split("];", 1)[0]
    return [(station, int(stage)) for station, stage in ROOM.findall(text)]


class RoadToPeace(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_lessons_reviews_and_jeepney(self):
        run = subprocess.run(["node", "--test", str(ROAD / "tests" / "journey.test.js")],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout[-3000:])

    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_ps4_controller(self):
        run = subprocess.run(["node", "--test", str(ROAD / "tests" / "gamepad.test.js")],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout[-3000:])

    def test_controller_file_is_offline_and_the_same_in_both_places(self):
        pad = (ROAD / "gamepad.js").read_text(encoding="utf-8")
        self.assertEqual(pad, (ROOT / "app/perch-stories/ufa_salawat/vr/gamepad.js").read_text(encoding="utf-8"))
        self.assertIn("'gamepad.js'", (VR / "sw.js").read_text(encoding="utf-8"))

    def test_both_sides_name_the_same_rooms(self):
        world, road = rooms_in(VR / "road-gate.js"), rooms_in(ROAD / "game.js")
        self.assertEqual(len(world), 8)
        self.assertEqual(world, road)
        text = (VR / "palace-rooms-data.js").read_text(encoding="utf-8")
        places = {p["station"]: p for p in json.JSONDecoder().raw_decode(text[text.index("["):])[0]}
        words = [{w["word"] for w in places[s]["rooms"][n].get("words") or []} if s else set() for s, n in world]  # the Night Train has no room yet
        self.assertIn("йондоҙ", words[0])
        self.assertIn("ейән", words[4])
        self.assertEqual(words[7], {"йондоҙ", "тыныслыҡ"})  # star and peace, together at the end

    def test_every_link_it_teaches_is_in_the_net(self):
        text = (ROAD / "net-data.js").read_text(encoding="utf-8")
        data = json.loads(text[text.index("{"):].rstrip().rstrip(";"))
        net = json.loads((ROOT / "net" / "bashtat_net.json").read_text(encoding="utf-8"))
        links = {frozenset((e["a"], e["b"])) for e in net["edges"]}
        missing = [(a, b) for a, near in data["edges"].items() for b, _ in near if frozenset((a, b)) not in links]
        self.assertEqual(missing, [])

    @unittest.skipUnless((ROOT / ".git").exists(), "Not a Git checkout")
    def test_every_voice_is_really_in_the_repository(self):
        # *.mp3 is ignored in this folder unless listed, so a voice can exist on one laptop and reach nobody else.
        run = subprocess.run(["git", "ls-files", str(ROAD / "voices")], cwd=ROOT, capture_output=True, text=True)
        kept = {p.split("/voices/")[1] for p in run.stdout.splitlines()}
        text = (ROAD / "net-data.js").read_text(encoding="utf-8")
        data = json.loads(text[text.index("{"):].rstrip().rstrip(";"))
        named = {n["v"] for n in data["nodes"].values() if "v" in n}
        named |= {f for line in data["jeep"] for cast in line["w"] for f in cast.values()}
        self.assertEqual(sorted(named - kept), [])
        self.assertEqual(len(run.stdout.splitlines()), len(list((ROAD / "voices").rglob("*.mp3"))))

    def test_the_world_loads_the_door_and_saves_the_road_offline(self):
        self.assertIn('src="road-gate.js"', (VR / "index.html").read_text(encoding="utf-8"))
        worker = (VR / "sw.js").read_text(encoding="utf-8")
        self.assertIn("road-to-peace/net-data.js", worker)
        for name in ("index.html", "world.js", "journey.js", "sound.js", "game.js"):
            self.assertTrue((ROAD / name).is_file())
            self.assertIn(f"'{name}'", worker)


if __name__ == "__main__":
    unittest.main()
