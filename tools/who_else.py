"""Who else is changing the same files? Run this before starting work, and again before opening a pull request.

    python tools/who_else.py app/vr-expanding-world     # branches that changed this folder and are not in main
    python tools/who_else.py                            # the same for the files changed on the current branch

It fetches from GitHub and only reads. A branch listed here holds work that main does not have yet: build on it, wait
for it, or agree who goes first. Branches untouched for 14 days are left out (--days 60 looks further back).
Exit code 1 means somebody else is there.
"""
import argparse
import subprocess
import sys
import time


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def overlaps(paths: list[str], main: str = "origin/main", days: int = 14, skip: str = "") -> list[tuple[str, str, list[str]]]:
    """(branch, last commit, shared files) for every remote branch whose unmerged work touches the paths."""
    found = []
    refs = git("for-each-ref", "--sort=-committerdate", "--format=%(refname:short)%09%(committerdate:unix)%09%(committerdate:short) %(subject)",
               "refs/remotes/origin")
    for line in refs.splitlines():
        ref, when, last = line.split("\t", 2)
        if ref in (main, "origin", "origin/HEAD", skip) or int(when) < time.time() - days * 86400:
            continue
        if git("rev-list", "--count", f"{main}..{ref}").strip() == "0":
            continue
        files = [f for f in git("-c", "core.quotepath=off", "diff", "--name-only", f"{main}...{ref}", "--", *paths).splitlines() if f]
        if files:
            found.append((ref.removeprefix("origin/"), last, files))
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--days", type=int, default=14)
    a = ap.parse_args()
    git("fetch", "--quiet", "origin")
    here = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    paths = a.paths or [f for f in git("-c", "core.quotepath=off", "diff", "--name-only", "origin/main...HEAD").splitlines() if f]
    if not paths:
        print("Name a folder: this branch has not changed anything yet.")
        return 0
    found = overlaps(paths, days=a.days, skip=f"origin/{here}")
    for branch, last, files in found:
        print(f"{branch}  ({last})\n   {len(files)} files, for example {', '.join(files[:3])}")
    behind = git("rev-list", "--count", "HEAD..origin/main").strip()
    print("Nobody else is there." if not found else f"{len(found)} branches hold work there that main does not have.")
    if behind != "0":
        print(f"This branch is {behind} commits behind main: merge origin/main before publishing.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
