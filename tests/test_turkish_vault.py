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


if __name__ == "__main__":
    unittest.main()
