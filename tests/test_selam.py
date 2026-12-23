"""The Сәлам course data: shape, no duplicates, and only Tatar text in the Tatar fields."""
import json
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import selam_plan  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "app" / "data" / "tatar" / "selam.json").read_text(encoding="utf-8"))
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҖҗҢңҺһ]")


class SelamData(unittest.TestCase):
    def test_modules_and_lessons(self):
        self.assertEqual([m["id"] for m in DATA["modules"]], [f"m{i + 1}" for i in range(len(DATA["modules"]))])
        for m in DATA["modules"]:
            self.assertEqual([l["n"] for l in m["lessons"]], list(range(1, len(m["lessons"]) + 1)), m["id"])

    def test_items(self):
        for m in DATA["modules"]:
            for l in m["lessons"]:
                where = f"{m['id']} lesson {l['n']}"
                self.assertGreaterEqual(len(l["words"]), 4, where)
                tts = [w["tt"] for w in l["words"]]
                self.assertEqual(len(tts), len(set(tts)), f"{where}: duplicate word")
                for x in l["words"] + l.get("frames", []) + l.get("situations", []):
                    self.assertTrue(CYR.search(x["tt"]) and not re.search(r"[A-Za-z]", x["tt"]), x)
                    self.assertTrue(x["en"].strip(), x)

    def test_situation_answers_are_distinct(self):
        for m in DATA["modules"]:
            sits = [s["tt"] for l in m["lessons"] for s in l.get("situations", [])]
            self.assertEqual(len(sits), len(set(sits)), m["id"])

    def test_sentence_quiz_has_one_right_answer(self):
        for m in DATA["modules"]:
            frames = [f for l in m["lessons"] for f in l.get("frames", [])]
            self.assertGreaterEqual(len(frames), 4, m["id"])
            self.assertEqual(len(frames), len({f["tt"] for f in frames}), m["id"])
            self.assertEqual(len(frames), len({f["en"] for f in frames}), m["id"])

    def test_gaps_can_be_filled(self):
        for m in DATA["modules"]:
            words = set()
            for f in (f for l in m["lessons"] for f in l.get("frames", [])):
                shown, word = selam_plan.gap(f["tt"])
                self.assertEqual(shown.count("_____"), 1)
                self.assertEqual(shown.replace("_____", word).lower(), f["tt"].lower())
                words.add(word)
            self.assertGreaterEqual(len(words), 4, m["id"])

    def test_every_pace_covers_every_lesson_once_in_order(self):
        every = [(a, b) for a, m in enumerate(DATA["modules"]) for b in range(len(m["lessons"]))]
        for n, _ in selam_plan.PACES:
            plan = selam_plan.weeks(DATA["modules"], n)
            self.assertEqual([x for w in plan for x in w], every)
            self.assertLessEqual(max(map(len, plan)) - min(map(len, plan)), 1)

    def test_kem_and_narse_both_present(self):
        for m in DATA["modules"]:
            kem = {w["kem"] for l in m["lessons"] for w in l["words"] if "kem" in w}
            if kem:
                self.assertEqual(kem, {True, False}, m["id"])


if __name__ == "__main__":
    unittest.main()
