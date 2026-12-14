"""Türkiye Vault (tools/turkish_vault.py): the vault is the master copy of Turkish Mind."""
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import turkish_vault as tv  # noqa: E402

LINK = re.compile(r"\[\[([^\]|#]+)")


class Vault(unittest.TestCase):
    def test_files_match_the_vault(self):
        for path, text in tv.build().items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, path.name)

    def test_every_note_is_three_steps_or_fewer_from_the_hub(self):
        notes = {p.stem: p for p in tv.VAULT.rglob("*.md") if "_data" not in p.parts}
        graph = {n: set() for n in notes}
        for n, p in notes.items():
            for target in LINK.findall(p.read_text(encoding="utf-8")):
                if target in notes:
                    graph[n].add(target)
                    graph[target].add(n)
        dist, todo = {tv.HUB: 0}, deque([tv.HUB])
        while todo:
            n = todo.popleft()
            for m in graph[n]:
                if m not in dist:
                    dist[m] = dist[n] + 1
                    todo.append(m)
        far = sorted(n for n in notes if dist.get(n, 99) > 3)
        self.assertEqual(far, [])
        broken = sorted({t for p in notes.values() for t in LINK.findall(p.read_text(encoding="utf-8")) if t not in notes})
        self.assertEqual(broken, [])          # 0 broken links

    def test_edit_a_note_and_my_notes_survive(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            for name in ("VAULT", "TSV", "STATIONS", "POOK", "SONGS"):
                src = getattr(tv, name)
                dst = tmp / src.name
                (shutil.copytree if src.is_dir() else shutil.copy)(src, dst)
                setattr(self, "_old_" + name, src)
                setattr(tv, name, dst)
            note = tv.VAULT / "words" / "barış.md"
            text = note.read_text(encoding="utf-8").replace("## My notes\n", "## My notes\n\nMy friend says this often.\n")
            text = text.replace('english: "peace"', 'english: "peace (and quiet)"')
            note.write_text(text, encoding="utf-8")
            files = tv.build()
            self.assertIn("barış\tpeace (and quiet)\tnoun", files[tv.TSV])
            tv.export()                                       # export keeps My notes
            self.assertIn("My friend says this often.", note.read_text(encoding="utf-8"))
        finally:
            for name in ("VAULT", "TSV", "STATIONS", "POOK", "SONGS"):
                setattr(tv, name, getattr(self, "_old_" + name))
            shutil.rmtree(tmp)


class VerbSheet(unittest.TestCase):
    def test_every_walk_verb_has_a_sheet_with_seven_tenses(self):
        import json
        d = json.loads(tv.VERBS.read_text(encoding="utf-8"))
        words = json.loads((ROOT / "app" / "data" / "turkish" / "words.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(v["infinitive"] for v in d["verbs"]),
                         sorted(w["bashkir"] for w in words if w["pos"] == "verb"))
        for v in d["verbs"]:
            self.assertEqual([t["key"] for t in v["tenses"]], [t[0] for t in tv.TENSES], v["infinitive"])
            for t in v["tenses"]:
                self.assertEqual([r[0] for r in t["rows"]], tv.PERSONS, v["infinitive"])

    def test_a_filled_cell_reaches_the_app_data(self):
        f = tv.VAULT / "verbs" / "gelmek (fiil).md"
        text = f.read_text(encoding="utf-8").replace("| ben | … | … |", "| ben | geliyorum | gelmiyorum |", 1)
        meta = tv.parse(text)
        tmp = pathlib.Path(tempfile.mkdtemp()) / f.name
        tmp.write_text(text, encoding="utf-8")
        sheet = tv.read_sheet(tmp, meta)
        self.assertEqual(sheet["tenses"][0]["rows"][0], ["ben", "geliyorum", "gelmiyorum"])
        shutil.rmtree(tmp.parent)


if __name__ == "__main__":
    unittest.main()
