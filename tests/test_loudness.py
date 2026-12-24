"""Every language plays at the same loudness: tools/loudness.py's gains reach both apps."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_gains_raise_quiet_languages_only():
    g = json.loads((ROOT / "app" / "data" / "shared" / "loudness.json").read_text(encoding="utf-8"))["gainDb"]
    assert min(g.values()) == 0  # the loudest language stays as recorded
    assert all(0 <= v <= 24 for v in g.values())


def test_explorer_uses_the_gains():
    js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
    assert "louder(a, p)" in js and "D.loudness" in js
    assert '"loudness":' in (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")


def test_walk_rules_only_in_journey():
    rules = json.loads((ROOT / "app" / "data" / "shared" / "practice.json").read_text(encoding="utf-8"))["walkRules"]
    assert rules["rules"][0]["name"].startswith("Ricci's rule")
    db = (ROOT / "palaces" / "tatar" / "tatar_db.json").read_text(encoding="utf-8")
    assert "Ricci" not in db


def test_bashkir_verb_sheet():
    import subprocess, sys
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "bashkir_verbs.py"), "--check"], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    js = (ROOT / "explorer" / "app.js").read_text(encoding="utf-8")
    assert '"baverbs"' in js and "viewTableSheet" in js
