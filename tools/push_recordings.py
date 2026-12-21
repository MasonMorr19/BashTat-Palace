"""Put the clips recorded on this PC on GitHub, safely, without touching your folder.

    python tools/push_recordings.py          # what push_recordings.bat runs
    python tools/push_recordings.py --dry    # only say what would go up

Your recordings live in this folder (palaces/tatar/audio_tat, palaces/bashkir/app/audio_bak).
The script:
  1. fetches the latest main from GitHub,
  2. makes a fresh copy of it next to this folder (a git worktree, removed at the end),
  3. copies in every clip that main does not have yet, and merges the two index.json files
     (main's entries are kept; yours are added),
  4. rebuilds the browser page there (explorer/data.js, web/bashtat.html) and runs the checks,
  5. commits and pushes it as a NEW branch "recordings-<date>-<time>" (never main), and
  6. opens GitHub's "create pull request" page for it in your browser.
Running it twice is safe: the second run only takes clips that are still not on main.

It also brings your shareable work along (📚 Text hunt, ➕ Add word): the open texts in corpus/open,
their sentences (app/data/<palace>/texts.json), your words (my_words.json) and the word inbox files.
Private texts (corpus/private) and the clips of their sentences NEVER go up.
Offline? The commit is kept as a local branch; run it again when you're online.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIP_DIRS = ["palaces/tatar/audio_tat", "palaces/bashkir/app/audio_bak", "palaces/turkish/audio_tr"]
SHARE = ["corpus/open", "inbox/bashkir.tsv", "inbox/tatar.tsv", "inbox/turkish.tsv"] + [
    f"app/data/{p}/{f}" for p in ("bashkir", "tatar", "turkish") for f in ("texts.json", "my_words.json")]
REPO_URL = "https://github.com/MasonMorr19/BashTat-Palace"


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def read_index(folder: Path) -> dict:
    f = folder / "index.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def private_keys() -> set[str]:
    """Clips of private texts' sentences: these stay on this PC."""
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import corpus
        return corpus.private_keys()
    except Exception as e:  # noqa: BLE001 - never risk uploading a private text's clips
        sys.exit(f"stopped: could not read your private texts ({e}). Nothing was pushed. "
                 "Run python tools/corpus.py build, then try again.")


def new_clips(mine: Path, theirs: Path, keep_back: set[str] = frozenset()) -> list[str]:
    """mp3 names that are in my folder AND in my index.json, but missing or different in theirs."""
    idx = read_index(mine)
    out = []
    for f in sorted(mine.glob("*.mp3")):
        if f.stem not in idx or f.name.endswith(".tmp.mp3"):
            continue                         # half-done (window closed mid-clip): not ready
        if f.stem in keep_back:
            continue                         # a private text's sentence: never uploaded
        t = theirs / f.name
        if not t.is_file() or md5(t) != md5(f):
            out.append(f.name)
    return out


def merged_index(mine: dict, theirs: dict, names: list[str]) -> dict:
    """main's index plus my entries for the clips I bring (mine wins for those clips only)."""
    out = dict(theirs)
    for n in names:
        k = n[:-4]
        if k in mine:
            out[k] = mine[k]
    return dict(sorted(out.items()))


def copy_shared(src_root: Path, dst_root: Path) -> list[str]:
    """Open texts, their sentences, your words and inbox files that differ from main."""
    changed = []
    for rel in SHARE:
        src = src_root / rel
        files = sorted(p for p in src.rglob("*") if p.is_file()) if src.is_dir() else ([src] if src.is_file() else [])
        for f in files:
            r = f.relative_to(src_root)
            dst = dst_root / r
            if not dst.is_file() or md5(dst) != md5(f):
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                changed.append(str(r).replace("\\", "/"))
    return changed


def copy_into(src_root: Path, dst_root: Path, keep_back: set[str] = frozenset()) -> dict[str, int]:
    counts = {}
    for d in CLIP_DIRS:
        mine, theirs = src_root / d, dst_root / d
        if not mine.is_dir():
            continue
        names = new_clips(mine, theirs, keep_back)
        counts[d] = len(names)
        if not names:
            continue
        theirs.mkdir(parents=True, exist_ok=True)
        for n in names:
            shutil.copy2(mine / n, theirs / n)
        idx = merged_index(read_index(mine), read_index(theirs), names)
        (theirs / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True),
                                           encoding="utf-8")
    return counts


def run(cmd, cwd, check=True):
    print("  >", " ".join(str(c) for c in cmd))
    r = subprocess.run(cmd, cwd=cwd, text=True)
    if check and r.returncode:
        sys.exit(f"stopped: {' '.join(str(c) for c in cmd)} failed (nothing was pushed)")
    return r.returncode


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="only count what would go up")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    py = sys.executable
    stamp = time.strftime("%Y%m%d-%H%M")
    branch = f"recordings-{stamp}"
    work = ROOT.parent / f"bashtat_push_{stamp}"
    run(["git", "fetch", "origin", "main"], ROOT)
    run(["git", "worktree", "add", "-b", branch, str(work), "origin/main"], ROOT)
    pushed = kept = False
    try:
        keep = private_keys()
        counts = copy_into(ROOT, work, keep)
        shared = copy_shared(ROOT, work)
        total = sum(counts.values())
        for d, n in counts.items():
            print(f"  {n:6,} new clips from {d}")
        for f in shared:
            print(f"  changed  {f}")
        if keep:
            print(f"  {len(keep):6,} sentences of private texts: their clips stay on this PC")
        if not total and not shared:
            print("\nNothing new: every clip and text in this folder is already on GitHub's main.")
            return
        if a.dry:
            print(f"\n--dry: {total:,} clips and {len(shared)} files would go up as branch {branch}.")
            return
        print("\nUpdating the browser page and checking...")
        run([py, "tools/build_explorer.py"], work)
        run([py, "tools/build_explorer.py", "--check"], work)
        run([py, "tools/check.py"], work)
        dirs = [d for d in CLIP_DIRS if (work / d).is_dir()]   # a palace with no clips yet has no folder
        run([py, "tools/corpus.py", "--check"], work)
        run(["git", "add", "-A", *dirs, *[s for s in SHARE if (work / s).exists()], "explorer/data.js", "web/bashtat.html"], work)
        msg = (f"Recordings and texts from this PC ({time.strftime('%Y-%m-%d')}): {total:,} clips, {len(shared)} files\n\n"
               + "\n".join(f"{n} in {d}" for d, n in counts.items()) + "".join(f"\n{f}" for f in shared))
        run(["git", "commit", "-q", "-m", msg], work)
        if run(["git", "push", "-u", "origin", branch], work, check=False):
            kept = True
            print(f"\nNo internet? Your work is committed on this PC as branch {branch}.")
            print("Run push_recordings.bat again when you're online: it makes a fresh branch from GitHub's main.")
            return
        pushed = True
        url = f"{REPO_URL}/compare/main...{branch}?expand=1"
        print(f"\nPushed {total:,} clips as branch {branch}.")
        print(f"Last step: open {url}\nand press 'Create pull request'. When the checks are green, merge it")
        print("(or just tell Claude in the BashTat thread, and it will).")
        if not a.no_browser:
            webbrowser.open(url)
    finally:
        run(["git", "worktree", "remove", "--force", str(work)], ROOT, check=False)
        if not pushed and not kept:
            run(["git", "branch", "-D", branch], ROOT, check=False)


if __name__ == "__main__":
    main()
