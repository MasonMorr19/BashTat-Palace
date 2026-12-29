"""The story walks: every clip is present and unchanged, every cue has its clip, and only designed or stock voices speak English."""
import hashlib
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "recordings" / "story-walks"
PUBLIC_MASON = "dbNx5GVSCCHMpkEnLXs2"
VOICES = {PUBLIC_MASON, "aI9y4xgz0WipmkK12j3B", "hpp4J3VqNfWAUOO0d1Us", "cgSgspJ2msm6clMCkdW9", "pFZP5JQG7iQjIQuC4Bku"}


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


class StoryWalks(unittest.TestCase):
    def setUp(self):
        self.clips = {c["file"]: c for c in load("manifest.json")["clips"]}

    def test_every_clip_matches_its_hash(self):
        for name, clip in self.clips.items():
            self.assertEqual(hashlib.sha256((HERE / name).read_bytes()).hexdigest(), clip["sha256"], name)

    def test_no_clip_is_left_out_of_the_manifest(self):
        self.assertEqual({p.relative_to(HERE).as_posix() for p in HERE.rglob("*.mp3")}, set(self.clips))

    def test_walk_uses_only_the_public_voices(self):
        spoken = [c for n, c in self.clips.items() if n.startswith("two-brothers/") and c["lang"] == "en"]
        self.assertTrue(spoken)
        self.assertLessEqual({c["voice_id"] for c in spoken}, VOICES)
        for cue in load("two-brothers/timeline.json")["cues"]:
            if cue.get("who") == "Mason":
                self.assertEqual(self.clips[cue["file"]]["voice_id"], PUBLIC_MASON)

    def test_cues_are_in_order_and_have_clips_and_english(self):
        end = 0
        for cue in load("two-brothers/timeline.json")["cues"]:
            self.assertGreaterEqual(cue["start"], end)
            self.assertGreater(cue["end"], cue["start"])
            end = cue["end"]
            for key in ("file", "english_file"):
                if key in cue:
                    self.assertIn(cue[key], self.clips)
            if cue["cue"] == "word":
                self.assertTrue(cue["english"])

    def test_every_scene_line_has_both_languages(self):
        for scene in load("scenes/scenes.json")["scenes"]:
            for line in scene["lines"]:
                self.assertTrue(line["line"] and line["english"])
                self.assertIn(line["file"], self.clips)
                self.assertIn(line["english_file"], self.clips)

    def test_local_lines_say_they_need_a_native_check(self):
        for name, clip in self.clips.items():
            if clip["lang"] in ("ba", "tt"):
                self.assertEqual(clip["native_review"], "pending", name)


if __name__ == "__main__":
    unittest.main()
