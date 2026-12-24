#!/usr/bin/env python3
"""Build the public web copy of BashTat (a claude.ai artifact, published with publish_files).

  python3 tools/build_artifact.py            # next version: V_1 -> V_1.1 -> V_1.2 ...
  python3 tools/build_artifact.py --same     # rebuild with the current version
  python3 tools/build_artifact.py --out DIR  # default /home/user/bashtat-artifact

The folder holds the same browser app as explorer/index.html (same app.js, data.js, styles), with:
- index.html: explorer/index.html + version under the title + tools/artifact/packs.js
- every clip of the four palaces, re-encoded to 16 kbps mono (needs ffmpeg; cached in
  ~/.cache/bashtat-artifact), packed into audio/<palace>-NN.mp3 bundles of about 1.5 MB
  (an artifact page cannot load raw.githubusercontent, 39,000 single files is too many, and one
  artifact version may hold at most 256 MiB);
  audio/index.json says where each clip sits; a bundle is fetched the first time a ▶ needs it
- every painted picture (not the .vN alternates), re-saved at JPEG quality 72 (needs Pillow) and packed
  as base64 into pictures/pics-NN.json (one artifact version may hold at most 512 files); packs.js
  shows them where app.js asks for palaces/<palace>/pictures/<id>.jpg
- net.html (the BashTat Net graph)

It only copies files that are already public in this repo, then fails loudly if any text file
holds a word on the blocked list (ask before adding any real person's or institution's name).
Same repo state -> same folder (clips are packed in sorted order).
"""
import argparse, base64, hashlib, io, json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "explorer"
ART = ROOT / "tools" / "artifact"
PACK_BYTES = 1_500_000
MARGIN = 8 * 2**20         # keep this far under LIMIT
LIMIT = 256 * 2**20          # the most one artifact version may hold (server said so on 2026-12-22)
KBPS = 16                    # clips are 24 kbps in the repo; 16 kbps mono keeps all 39,000 under LIMIT
JPEG_Q = 72                  # pictures re-saved at this quality (about half the size, same 512 px)
PIC_PACK = 3_000_000         # about 3 MB of base64 pictures a file
CACHE = Path.home() / ".cache" / "bashtat-artifact"
PALACES = {"bashkir": "palaces/bashkir/app/audio_bak", "tatar": "palaces/tatar/audio_tat", "turkish": "palaces/turkish/audio_tr",
           "russian": "palaces/russian/audio_rus"}
COPY = ["app.js", "data.js", "verbs.js", "cases.js", "map.js", "style.css", "map/volga-map.js", "map/world-map.js",
        "vendor/leaflet/leaflet.js", "vendor/leaflet/leaflet.css", "vendor/leaflet/LICENSE"]
# Words and word pairs that must never reach the web copy (names and places the owner asked to keep out,
# and the private parts' names), kept as md5 prefixes so this public file does not spell them.
BLOCKED = {"06b81f6a583a", "102a6ed6587b", "2341302cc997", "26db2dd63032", "44b150f70065", "5923f54bacb9", "654f3272e3ef", "7c5668a9f029", "cb2d63b2b5b9"}
SEARCH = ("BashTat is a memory palace for learning Bashkir, Tatar, Turkish and Russian: walk through places, "
          "hear each word in a recorded voice, review with spaced repetition and drill verbs and cases. "
          "It looks like a study app with a sidebar of rooms, word cards, painted pictures and a map of the Volga region.")


def bump(v):
    parts = v.strip().removeprefix("V_").split(".")
    return f"V_{parts[0]}.1" if len(parts) == 1 else f"V_{parts[0]}.{int(parts[1]) + 1}"


def small_clip(f):
    """The clip at KBPS kbps, from the cache (key = md5 of the original) or made with ffmpeg."""
    b = f.read_bytes()
    c = CACHE / f"{KBPS}k" / (hashlib.md5(b).hexdigest() + ".mp3")
    if not c.is_file():
        c.parent.mkdir(parents=True, exist_ok=True)
        tmp = c.with_suffix(".tmp.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ac", "1", "-ar", "16000", "-b:a", f"{KBPS}k",
                        "-map_metadata", "-1", str(tmp)], check=True)
        tmp.replace(c)
    return c.read_bytes()


def news_only():
    """Clips left out of the web copy: the example sentences (FLORES+ news lines since V_1.1; since V_1.11
    the Tatoeba lines too, by the owner's choice 2026-12-23: Tatar alone was about 41 MB). They still show
    as text, ▶ falls back to the browser's voice, and the PC and Streamlit apps keep every recording.
    A line that a palace walk, station or Perch room also says keeps its clip."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_explorer import clip_key
    s = (EX / "data.js").read_text(encoding="utf-8")
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    walk = [d["palaces"], d["rooms"].get("talks", [])]
    said = set()

    def strings(x):
        if isinstance(x, str):
            said.add(clip_key(x))
        elif isinstance(x, dict):
            for v in x.values():
                strings(v)
        elif isinstance(x, list):
            for v in x:
                strings(v)
    strings(walk)
    skip, keep = set(), set()
    for pid, folder in PALACES.items():
        ex = ROOT / "app/data" / pid / "examples.json"
        if ex.is_file():
            for x in json.loads(ex.read_text(encoding="utf-8")).get("sentences", []):
                k = clip_key(x["t"])
                (keep if k in said else skip).add(f"{folder}/{k}.mp3")
        pook = ROOT / "app/data" / pid / "pook.json"
        if pook.is_file():
            for place in json.loads(pook.read_text(encoding="utf-8")).get("pook", []):
                for r in place["rooms"]:
                    keep.update(f"{folder}/{clip_key(x['t'])}.mp3" for x in r.get("sentences", []))
    return skip - keep


def _walk_and_open():
    s = (EX / "data.js").read_text(encoding="utf-8")
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    return d["palaces"], d.get("open", {})


def said_keys():
    """Clip keys of every line the palaces themselves say (walks, stations, Perch rooms)."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_explorer import clip_key
    said = set()

    def strings(x):
        if isinstance(x, str):
            said.add(clip_key(x))
        elif isinstance(x, dict):
            for v in x.values():
                strings(v)
        elif isinstance(x, list):
            for v in x:
                strings(v)
    s = (EX / "data.js").read_text(encoding="utf-8")
    strings([_walk_and_open()[0], json.loads(s[s.index("{"):s.rindex("}") + 1])["rooms"].get("talks", [])])
    return said


def dictionary_rank(pid):
    """Clip key -> sort key for a palace's open-dictionary words: the words its example sentences use
    most come first (then shorter, then alphabetical), so a budget keeps the everyday words."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_explorer import clip_key, norm
    o = _walk_and_open()[1].get(pid, {})
    freq = {}
    for x in o.get("sentences", []):
        for t in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", norm(x[0])):
            freq[t] = freq.get(t, 0) + 1
    ex = ROOT / "app/data" / pid / "examples.json"
    if ex.is_file():
        for x in json.loads(ex.read_text(encoding="utf-8")).get("sentences", []):
            for t in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", norm(x["t"])):
                freq[t] = freq.get(t, 0) + 1
    rank = {}
    for e in o.get("entries", []):
        w = norm(e[0])
        rank.setdefault(clip_key(e[0]), (-freq.get(w, 0), len(w), w))
    return rank


def share_out(sizes, room):
    """Water-fill: each palace gets an equal share of room; what one palace does not need goes to the rest.
    sizes = {palace: [bytes of each extra clip, best first]}; returns {palace: how many clips fit}."""
    left, need = room, {p: sum(v) for p, v in sizes.items()}
    cap, open_ = {}, set(sizes)
    while open_:
        share = left / len(open_)
        small = [p for p in open_ if need[p] <= share]
        if not small:
            for p in open_:
                cap[p] = share
            break
        for p in small:
            cap[p] = need[p]
            left -= need[p]
            open_.discard(p)
    fit = {}
    for p, v in sizes.items():
        n, used = 0, 0
        while n < len(v) and used + v[n] <= cap[p]:
            used += v[n]
            n += 1
        fit[p] = n
    return fit


def pack_audio(out, room):
    """Concatenate clips into <palace>-NN.mp3 bundles (MP3 frames join cleanly).

    Every clip a palace walk, station or Perch says goes in. The other clips (mostly open-dictionary
    words: Turkish alone has 46,000) share what is left of `room` bytes equally between the four
    languages (owner 2026-12-23: "fit what you can and what is reasonable for each of the four
    languages"), most-used words first. A word left out still plays with the browser's voice;
    the PC and Streamlit apps keep every recording."""
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed to make the small clips")
    (out / "audio").mkdir(parents=True)
    packs, m = [], {}
    skip, said = news_only(), said_keys()
    chosen, extras, report = {}, {}, {}
    for pid, folder in PALACES.items():
        files = [f for f in sorted((ROOT / folder).glob("*.mp3")) if f"{folder}/{f.name}" not in skip]
        with ThreadPoolExecutor() as ex:
            small = dict(zip(files, ex.map(small_clip, files)))
        rank = dictionary_rank(pid)
        core = [f for f in files if f.stem in said]
        rest = sorted((f for f in files if f.stem not in said),
                      key=lambda f: (0,) + rank[f.stem] if f.stem in rank else (1, 0, 0, f.stem))
        chosen[pid], extras[pid] = (core, small), rest
        room -= sum(len(small[f]) for f in core)
    if room < 0:
        sys.exit(f"the palace clips alone are {-room / 2**20:.1f} MiB over the budget")
    fit = share_out({p: [len(chosen[p][1][f]) for f in extras[p]] for p in PALACES}, room)
    for pid, folder in PALACES.items():
        core, small = chosen[pid]
        keep = set(core) | set(extras[pid][:fit[pid]])
        report[pid] = (len(core), fit[pid], len(extras[pid]))
        cur, n = bytearray(), 0

        def flush():
            nonlocal cur, n
            if cur:
                name = f"{pid}-{n:02d}.mp3"
                (out / "audio" / name).write_bytes(bytes(cur))
                packs.append(name)
                cur, n = bytearray(), n + 1
        for f in sorted(keep):
            b = small[f]
            if cur and len(cur) + len(b) > PACK_BYTES:
                flush()
            m[f"{folder}/{f.name}"] = [len(packs), len(cur), len(b)]
            cur += b
        flush()
    assert m and all(v[0] < len(packs) for v in m.values()), "no clips packed"
    (out / "audio" / "index.json").write_text(json.dumps({"packs": packs, "map": m}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for pid, (c, f, e) in report.items():
        print(f"  {pid}: {c} palace clips + {f} of {e} other clips")
    return len(m), len(packs)


def pictures(out):
    """Pack every painted picture (not the .vN alternates) into pictures/pics-NN.json files of
    {repo path: base64 JPEG}: one artifact version may hold at most 512 files."""
    from PIL import Image
    (out / "pictures").mkdir()
    packs, m, cur, size = [], {}, {}, 0

    def flush():
        nonlocal cur, size
        if cur:
            name = f"pics-{len(packs):02d}.json"
            (out / "pictures" / name).write_text(json.dumps(cur, separators=(",", ":")), encoding="utf-8")
            packs.append(name)
            cur, size = {}, 0
    for pid in PALACES:
        for f in sorted((ROOT / "palaces" / pid / "pictures").glob("*.jpg")):
            if re.search(r"\.v\d+\.jpg$", f.name):
                continue
            o = io.BytesIO()
            Image.open(f).convert("RGB").save(o, "JPEG", quality=JPEG_Q, optimize=True, progressive=True)
            b = o.getvalue() if o.tell() < f.stat().st_size else f.read_bytes()
            s64 = base64.b64encode(b).decode()
            if cur and size + len(s64) > PIC_PACK:
                flush()
            key = f.relative_to(ROOT).as_posix()
            cur[key], m[key], size = s64, len(packs), size + len(s64)
    flush()
    (out / "pictures" / "index.json").write_text(json.dumps({"packs": packs, "map": m}, separators=(",", ":")), encoding="utf-8")
    return len(m)


# rooms left off the web copy's sidebar (user's card 2026-12-23: "Web copy only"); the PC app keeps them all.
# Add word, Text hunt and Study files need the PC; Eleven Pillars only explains the app; Truth Unveiled repeats
# Golden Light; Independence is political text. Owner 2026-12-23: also leave Sacred Practice, Radio & podcasts and
# TV & World TV to the PC and Streamlit apps, to keep room for more stations.
HIDE = ["pillars", "study", "addword", "hunt", "zir", "indep", "truth", "sacred", "radio", "tv"]


OPEN_PALACES = ("bashkir", "tatar", "turkish", "russian")


def slim_data(path):
    """Empty the TV and radio lists in the web copy's data.js: their rooms are hidden there."""
    s = path.read_text(encoding="utf-8")
    head, body = s.split("window.BASHTAT = ", 1)
    d = json.loads(body.rstrip().rstrip(";"))
    d["tv"], d["media"] = {}, {"radio": [], "podcasts": []}
    # one file may hold at most 16 MiB: each palace's open dictionary goes in its own open-<palace>.js,
    # loaded right after data.js (index_html)
    opens = d.pop("open", {})
    d["open"] = {}
    path.write_text(head + "window.BASHTAT = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    for pid, o in opens.items():
        (path.parent / f"open-{pid}.js").write_text(
            f"window.BASHTAT.open[{json.dumps(pid)}] = " + json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n",
            encoding="utf-8")


def base_of(version):
    """The folder every file but index.html sits in, new for each version (V_1.14 -> v1-14/): the artifact
    server refuses to bring back a path that an earlier upload removed, so each version uses fresh paths
    and the last publish call removes the old version's files."""
    return "v" + version.removeprefix("V_").replace(".", "-") + "/"


def index_html(version):
    s = (EX / "index.html").read_text(encoding="utf-8")
    base = base_of(version)
    for tag in ("<title>БашТат · BashTat</title>", '<h1 class="brand">🏰 БашТат · BashTat</h1>', '<script src="data.js"></script>'):
        if tag not in s:
            sys.exit(f"explorer/index.html no longer has {tag!r}; update tools/build_artifact.py")
    s = s.replace("<title>БашТат · BashTat</title>", f'<title>БашТат · BashTat</title>\n<meta name="claude:search" content="{SEARCH}">')
    s = s.replace('<h1 class="brand">🏰 БашТат · BashTat</h1>',
                  f'<h1 class="brand">🏰 БашТат · BashTat</h1>\n  <p class="small" id="version">Web copy {version}</p>')
    s = s.replace('<script src="data.js"></script>',
                  '<script>window.BASHTAT_CLIPROOT = ""; window.BASHTAT_WEB = true; window.BASHTAT_HIDE = ' + json.dumps(HIDE) + ';</script>\n<script src="packs.js"></script>\n<script src="data.js"></script>\n' +
                  "\n".join(f'<script src="open-{p}.js"></script>' for p in OPEN_PALACES))
    s = re.sub(r'(<script src="|<link rel="stylesheet" href=")(?!https?:)([^"]+)"', lambda m: m.group(1) + base + m.group(2) + '"', s)
    return s.replace("window.BASHTAT_CLIPROOT = \"\";", f"window.BASHTAT_CLIPROOT = \"\"; window.BASHTAT_BASE = {json.dumps(base)};")


def check(out):
    bad = []
    for f in out.rglob("*"):
        if f.suffix in (".html", ".js", ".json", ".css") and f.parent.name != "pictures":
            w = re.findall(r"\w+", f.read_text(encoding="utf-8", errors="ignore").lower())
            for t in set(w) | {a + " " + b for a, b in zip(w, w[1:])}:
                if hashlib.md5(t.encode()).hexdigest()[:12] in BLOCKED:
                    bad.append(f"{f.relative_to(out)}: blocked word ({hashlib.md5(t.encode()).hexdigest()[:12]})")
    if bad:
        sys.exit("Blocked names in the web copy:\n" + "\n".join(bad[:20]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--same", action="store_true", help="keep the current version")
    ap.add_argument("--out", default="/home/user/bashtat-artifact")
    a = ap.parse_args()
    vf = ART / "VERSION"
    version = vf.read_text().strip() if a.same else bump(vf.read_text())
    if version != vf.read_text().strip():
        vf.write_text(version + "\n")
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for rel in COPY:
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(EX / rel, out / rel)
    slim_data(out / "data.js")
    shutil.copyfile(ART / "packs.js", out / "packs.js")
    shutil.copyfile(ROOT / "web" / "net.html", out / "net.html")
    (out / "index.html").write_text(index_html(version), encoding="utf-8")
    pics = pictures(out)
    so_far = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    clips, packs = pack_audio(out, LIMIT - MARGIN - so_far - 8 * 2**20)  # room for audio/index.json (about 6 MiB at 80,000 clips)
    check(out)
    base = out / base_of(version)
    base.mkdir()
    for x in sorted(out.iterdir()):
        if x.name != "index.html" and x != base:
            x.rename(base / x.name)
    files = sorted(p for p in out.rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in files)
    if len(files) > 500:
        sys.exit(f"{len(files)} files: one artifact version may hold at most 512")
    big = [p for p in files if p.stat().st_size > 16 * 2**20]
    if big:
        sys.exit(f"Over 16 MiB: {big}")
    if size > LIMIT - MARGIN:
        sys.exit(f"{size / 2**20:.1f} MiB is too close to the {LIMIT / 2**20:.0f} MiB an artifact may hold: lower KBPS or JPEG_Q")
    digest = hashlib.md5(b"".join(p.relative_to(out).as_posix().encode() + p.read_bytes() for p in files)).hexdigest()
    print(f"{version}: {len(files)} files, {size / 2**20:.1f} MiB, {clips} clips in {packs} bundles, {pics} pictures, md5 {digest}")


if __name__ == "__main__":
    main()
