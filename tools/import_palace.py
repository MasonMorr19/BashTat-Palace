"""Copy a palace in from its source repo and record where it came from.

    python tools/import_palace.py tatar   /path/to/tatar-memory-palace
    python tools/import_palace.py bashkir /path/to/Bashkort_Dictionary [/path/to/Basqort]

The source must be a git checkout. What gets copied, and to where, is set in
COPY below. Running it twice from the same commit gives the same files and the
same PROVENANCE.json (sorted, no timestamps). Caches are never copied.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_PARTS = {".git", "__pycache__", "node_modules", ".claude", ".github"}
SKIP_SUFFIX = {".pyc"}

# palace id -> list of (source repo, source path, target path under the palace folder)
COPY = {
    "tatar": [
        ("MasonMorr19/tatar-memory-palace", ".", "."),
    ],
    "bashkir": [
        ("MasonMorr19/Bashkort_Dictionary", "bashkir_memory_palace_enhanced_app", "app"),
        ("MasonMorr19/Bashkort_Dictionary", "ufa_memory_palace.html", "extras/ufa_memory_palace.html"),
        ("MasonMorr19/Bashkort_Dictionary", "ufa-memory-palace-prompts.md", "extras/ufa-memory-palace-prompts.md"),
        ("MasonMorr19/Bashkort_Dictionary", "bashkir-america-storymap (1).html", "extras/bashkir-america-storymap.html"),
        ("MasonMorr19/Basqort", "tools/bashkir_voice", "tools/bashkir_voice"),
        ("MasonMorr19/Basqort", "tests/test_bashkir_voice.py", "tests/test_bashkir_voice.py"),
        ("MasonMorr19/Basqort", "docs/bashkir-palace-plan.md", "docs/bashkir-palace-plan.md"),
    ],
}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def wanted(rel):
    return not (set(rel.parts) & SKIP_PARTS) and rel.suffix not in SKIP_SUFFIX


def commit_of(src):
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=src, capture_output=True,
                          text=True, check=True).stdout.strip()


def tracked(src):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=src, capture_output=True, check=True).stdout
    return [pathlib.PurePosixPath(p) for p in out.decode("utf-8").split("\0") if p]


def import_palace(pid, sources):
    man = json.loads((ROOT / "palaces.json").read_text(encoding="utf-8"))
    palace = next(p for p in man["palaces"] if p["id"] == pid)
    dest_root = ROOT / palace["folder"]
    by_repo = {}
    for repo, src_path, target in COPY[pid]:
        by_repo.setdefault(repo, []).append((src_path, target))
    if len(sources) != len(by_repo):
        sys.exit(f"{pid} needs {len(by_repo)} source checkout(s): {', '.join(by_repo)}")
    prov = {"palace": pid, "sources": []}
    files = {}
    for (repo, items), src in zip(by_repo.items(), sources):
        src = pathlib.Path(src).resolve()
        paths = tracked(src)
        entry = {"repo": repo, "commit": commit_of(src), "paths": []}
        for src_path, target in items:
            sp = pathlib.PurePosixPath(src_path)
            hits = [p for p in paths if sp == pathlib.PurePosixPath(".") or p == sp or sp in p.parents]
            hits = [p for p in hits if wanted(p)]
            if not hits:
                sys.exit(f"nothing to copy for {repo}:{src_path}")
            for p in hits:
                rel = p if str(sp) == "." else (pathlib.PurePosixPath(p.name) if p == sp else p.relative_to(sp))
                out = dest_root / target / rel if p != sp else dest_root / target
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src / p, out)
                files[str(out.relative_to(dest_root).as_posix())] = md5(out)
            entry["paths"].append({"from": src_path, "to": target})
        prov["sources"].append(entry)
    prov["repo"] = prov["sources"][0]["repo"]
    prov["commit"] = prov["sources"][0]["commit"]
    prov["files"] = dict(sorted(files.items()))
    (dest_root / "PROVENANCE.json").write_text(
        json.dumps(prov, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    palace["imported"] = True
    (ROOT / "palaces.json").write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{pid}: {len(files)} files copied into {palace['folder']}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in COPY:
        sys.exit(__doc__)
    import_palace(sys.argv[1], sys.argv[2:])
