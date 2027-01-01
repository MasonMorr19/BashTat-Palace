"""BashTat health check: zero dependencies, fails loudly.

Run:  python tools/check.py [--summary health.md]
Checks the invariants listed in docs/PLAN.md ("Invariants").
"""
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_manifest(root=ROOT):
    return json.loads((root / "palaces.json").read_text(encoding="utf-8"))


def tracked_files(root):
    """Files git tracks (or would track). Empty list outside a git checkout."""
    try:
        res = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return []
    return res.stdout.splitlines()


# The public narrator has one designed voice. The owner's real voice never belongs in this repository.
NARRATOR_VOICE = "dbNx5GVSCCHMpkEnLXs2"  # ElevenLabs "Mason - Public (generic)"
PRIVATE_NAMES = ("app/places/local/", "palacenarrator/", "clip-links.json", "narrator.env", "my-voice-fingerprints.json")


def private_narrator_files(paths):
    """Tracked files that belong to the owner's private narrator kit."""
    return [p for p in paths if any(("/" + p.lower()).find("/" + name) >= 0 for name in PRIVATE_NAMES)]


def narrator_problems(folder):
    lines = json.loads((folder / "lines.json").read_text(encoding="utf-8"))["lines"]
    errors = []
    seen = {}
    ids, names = set(), set()
    clips = {p.name for p in (folder / "clips").glob("*.mp3") if p.is_file()}
    for line in lines:
        key, name = line["id"], line["file"]
        if key in ids:
            errors.append(f"duplicate narrator ID {key}")
        if name in names or name != key + ".mp3" or "/" in name or "\\" in name:
            errors.append(f"invalid or repeated narrator file {name}")
        if line["ready"] and name not in clips:
            errors.append(f"missing ready clip {name}")
        if name in clips:
            if not line["ready"]:
                errors.append(f"clip {name} exists but its line is not marked ready")
            if line.get("voice_id") != NARRATOR_VOICE:
                errors.append(f"clip {name} is not recorded as the public generic voice")
            sha = hashlib.sha256((folder / "clips" / name).read_bytes()).hexdigest()
            if line.get("sha256") != sha:
                errors.append(f"clip {name} does not match its sha256")
            if sha in seen:
                errors.append(f"clips {seen[sha]} and {name} are the same sound")
            seen.setdefault(sha, name)
        ids.add(key)
        names.add(name)
    errors.extend(f"unlisted narrator clip {name}" for name in sorted(clips - names))
    return errors


def problems(root=ROOT):
    out = []
    man = load_manifest(root)
    ids = [p["id"] for p in man["palaces"]]
    if sorted(ids) != ["bashkir", "russian", "tatar", "turkish"]:
        out.append(f"expected four palaces (bashkir, tatar, turkish, russian), got {ids}")
    for p in man["palaces"]:
        folder = root / p["folder"]
        if not folder.is_dir():
            out.append(f"{p['id']}: folder {p['folder']} is missing")
            continue
        if not (folder / "README.md").is_file():
            out.append(f"{p['id']}: {p['folder']}/README.md is missing")
        if not p.get("sources"):
            out.append(f"{p['id']}: no source repo listed")
        if p.get("imported"):
            prov = folder / "PROVENANCE.json"
            if not prov.is_file():
                out.append(f"{p['id']}: imported but PROVENANCE.json is missing")
            else:
                data = json.loads(prov.read_text(encoding="utf-8"))
                for key in ("repo", "commit", "files"):
                    if key not in data:
                        out.append(f"{p['id']}: PROVENANCE.json lacks '{key}'")
    for path in tracked_files(root):
        if "__pycache__" in path or path.endswith(".pyc"):
            out.append(f"committed cache file: {path}")
    net = root / "net" / "bashtat_net.json"
    if net.exists():
        g = json.loads(net.read_text(encoding="utf-8"))
        nodes = {n["id"] for n in g.get("nodes", [])}
        for e in g.get("edges", []):
            if e["a"] not in nodes or e["b"] not in nodes:
                out.append(f"net: broken edge {e}")
    return out


def summary(found, root=ROOT):
    """A short Markdown report for the CI page and the pull request."""
    man = load_manifest(root)
    lines = ["## BashTat health", "",
             "| Palace | Imported | Source commit | Files | Vault notes |",
             "|---|---|---|---|---|"]
    for p in man["palaces"]:
        folder = root / p["folder"]
        prov_file = folder / "PROVENANCE.json"
        commit, files = "-", "-"
        if prov_file.is_file():
            prov = json.loads(prov_file.read_text(encoding="utf-8"))
            commit, files = prov.get("commit", "-")[:7], str(len(prov.get("files", {})))
        notes = sum(1 for _ in folder.rglob("*.md") if "Vault" in _.relative_to(folder).parts[0])
        lines.append(f"| {p['id']} | {'yes' if p.get('imported') else 'not yet'} | {commit} | {files} | {notes or '-'} |")
    lines += ["", "**Invariants:** " + ("all hold" if not found else f"{len(found)} broken"), ""]
    lines += [f"- FAIL {f}" for f in found]
    return "\n".join(lines) + "\n"


def main():
    found = problems()
    found.extend(narrator_problems(ROOT / "app/vr-expanding-world/narrator"))
    found.extend(f"private narrator file in the public repository: {p}" for p in private_narrator_files(tracked_files(ROOT)))
    if "--summary" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--summary") + 1])
        out.write_text(summary(found), encoding="utf-8")
    for p in found:
        print("FAIL", p)
    if found:
        sys.exit(1)
    print(f"BashTat check OK: {len(load_manifest()['palaces'])} palaces, folders and provenance in order")


if __name__ == "__main__":
    main()
