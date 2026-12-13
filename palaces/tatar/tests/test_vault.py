"""The vault is the master copy: building from it must reproduce the app's database exactly."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import vault  # noqa: E402


class Vault(unittest.TestCase):
    def test_app_matches_vault(self):
        db = vault.build()
        self.assertEqual(db, json.loads(vault.DB.read_text(encoding="utf-8")))

    def test_round_trip_keeps_my_notes(self):
        db = vault.build()
        with tempfile.TemporaryDirectory() as d:
            old = vault.VAULT
            vault.VAULT = Path(d) / "Tatar Vault"
            try:
                vault.export(db)
                f = next((vault.VAULT / "verbs").glob("*.md"))
                f.write_text(f.read_text(encoding="utf-8") + "my own line\n", encoding="utf-8")
                vault.export(db)  # a second export changes nothing of mine
                self.assertIn("my own line", f.read_text(encoding="utf-8"))
                self.assertEqual(vault.build(), db)
            finally:
                vault.VAULT = old

    def test_plain_yaml_string_is_accepted(self):
        meta, _ = vault.parse('---\nen: to go\nback: true\n---\nbody')
        self.assertEqual(meta, {"en": "to go", "back": True})

    def test_unique_note_names(self):
        used = set()
        self.assertEqual([vault.note_name(x, used) for x in ["ал", "Ал", "a/b?"]], ["ал", "Ал (2)", "ab"])


if __name__ == "__main__":
    unittest.main()
