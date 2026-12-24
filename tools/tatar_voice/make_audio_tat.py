"""Record the Tatar words and lines of Tatar Mind with Meta's MMS Tatar voice (facebook/mms-tts-tat).

Why a letter swap: the stock MMS-tat alphabet lacks ө ң җ һ and silently drops them.
Its vocabulary has μ њ ђ ћ in their place, so we write those before speaking
(ө->μ, ң->њ, җ->ђ, һ->ћ; from the Kiraminev model card, checked against vocab.json).

Runs on the PC (CPU, about 2-3 s a line), in CHUNKS, the standing rule for long PC jobs:
  * a chunk of --chunk clips (default 500), then the index is saved, and with --push
    the chunk is committed and pushed to the current branch (never main);
  * put a file named STOP next to the clips (palaces/tatar/audio_tat/STOP) to pause
    before the next chunk; delete it and run again to go on (clips already made are skipped);
  * --hours caps the run (default 3).

    py tools/tatar_voice/make_audio_tat.py --list              # count and show texts, record nothing
    py tools/tatar_voice/make_audio_tat.py --limit 20          # a first small batch to judge by ear
    py tools/tatar_voice/make_audio_tat.py --chunk 500 --push  # the full run
    py tools/tatar_voice/make_audio_tat.py --model Kiraminev/mms-tts-tat-tatartts-120m   # the fine-tune

Two standing rules (the user's, 13 December 2026), on by default:
  * RUSSIAN VOICE for what is not Tatar: single letters, Russian loanwords listed in
    tools/tatar_voice/russian_voice.txt (edit it by ear), and any text with ц щ ё ъ and no
    Tatar-only letter are read by facebook/mms-tts-rus, the received pronunciation.
  * CRISP ENDINGS: MMS voices tend to swallow the last consonant or vowel. A single word is
    spoken in beats (рәх-мәт, the chunking rule), the line gets a closing stop when the voice
    knows ".", and every clip gets 0.3 s of silence after it so players don't clip the end.
    Compare with --no-crisp on a --limit 20 batch and let your ear decide.

Reads app/data/tatar/*.json (made from the Tatar Vault). Writes palaces/tatar/audio_tat/<key>.mp3,
index.json and letters.html (a page to check ө ү ә ң җ һ by ear). key = md5 of the tidied text,
the same key the app uses. Model licence: CC BY-NC 4.0 (study, not selling).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from say_numbers import misread, say_numbers  # noqa: E402

DATA = ROOT / "app" / "data" / "tatar"
OUT = ROOT / "palaces" / "tatar" / "audio_tat"
MODEL = "facebook/mms-tts-tat"
RUS_MODEL = "facebook/mms-tts-rus"
RUSSIAN_LIST = Path(__file__).with_name("russian_voice.txt")
TATAR_ONLY = re.compile(r"[ӘәӨөҮүҖҗҢңҺһ]")
RUSSIAN_ONLY = re.compile(r"[ЦцЩщЁёЪъ]")
CYR = re.compile(r"[А-Яа-яЁёӘәӨөҮүҖҗҢңҺһ]")
SWAP = {"ө": "μ", "ң": "њ", "җ": "ђ", "һ": "ћ"}
SPECIAL = "ә ө ү ң җ һ".split()
LETTER_NOTES = {
    "ә": "front a, like 'a' in English 'cat'",
    "ө": "rounded front vowel, like German ö",
    "ү": "rounded front vowel, like German ü",
    "ң": "the 'ng' of English 'sing' (like Tagalog ng in 'ngayon')",
    "җ": "a soft 'j', as in French 'jour' with a d before it",
    "һ": "an 'h' sound",
}
# verbs.json, worksheet_verbs.json: verb forms are made in the browser by the engine, so their
# clips come from verb_forms() below. guide.json is read by guide_texts(), which keeps only
# its Tatar strings (the guide also holds Bashkir bridge notes and English).
SKIP_FILES = {"channels.json", "media.json", "verbs.json", "worksheet_verbs.json", "guide.json",
              "lexicon.json", "examples.json"}  # open dictionary + sentences: only with --gaps dictionary sentences
BASHKIR_ONLY = re.compile(r"[ҘҙҪҫҠҡҒғ]")
VERB_TENSES = ("pres", "dpast", "catfut")   # the Worksheet's first three tabs


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(text).split()))


def key(text: str) -> str:
    return hashlib.md5(norm(text).encode("utf-8")).hexdigest()


def speakable(text: str, vocab: set[str] | None) -> str:
    """Numbers in words, lower-case, swap the four letters the voice spells differently, drop what it does not know."""
    t = say_numbers(norm(text), "tat").lower()
    for a, b in SWAP.items():
        t = t.replace(a, b)
    if vocab:
        t = "".join(c if c in vocab else " " for c in t)
    return " ".join(t.split())


def russian_words() -> set[str]:
    if not RUSSIAN_LIST.is_file():
        return set()
    return {norm(l).lower() for l in RUSSIAN_LIST.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#")}


def voice_for(text: str, russian: set[str]) -> str:
    """'rus' for what is not Tatar (letters, Russian loans), else 'tat'."""
    t = norm(text)
    letters = re.sub(r"[^\w]", "", t)
    if TATAR_ONLY.search(t):
        return "tat"
    if len(letters) == 1 or t.lower() in russian or RUSSIAN_ONLY.search(t):
        return "rus"
    return "tat"


def crisp(text: str) -> str:
    """Make endings heard, on the ORIGINAL spelling (before the letter swap):
    one word -> its beats (рәх-мәт); the line ends with a stop. Characters the
    voice lacks ('-' or '.') become spaces later, which still separates the beats."""
    sys.path.insert(0, str(ROOT / "tools"))
    from build_explorer import beats
    t = say_numbers(norm(text), "tat")      # the voice has no digits: "21 яшь" -> "егерме бер яшь"
    if " " not in t:
        t = beats(t)
    return t.rstrip(".!?,") + "."


def walk(obj, out):
    if isinstance(obj, str):
        s = norm(obj)
        if CYR.search(s) and len(s) <= 160 and not s.startswith("http"):
            out.append(s)
    elif isinstance(obj, dict):
        for v in obj.values():
            walk(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, out)


def guide_texts(data: Path = DATA) -> list[str]:
    """The Tatar strings of the Grammar guide: no Bashkir bridge notes ("BA ...", ҙ ҫ ҡ ғ),
    no suffix patterns ("-ны / -не"), no arrows; "ләкин / әмма" gives both words."""
    f = data / "guide.json"
    if not f.is_file():
        return []
    g = json.loads(f.read_text(encoding="utf-8"))
    raw: list[str] = []
    walk(g, raw)
    # the Sentences mode's 🔊 says the whole line: first chunk (tags off) + the verb chunk
    raw += [re.sub(r"</?[a-z]+>", "", x["c1"]) + " " + x["c2"] for x in g.get("sentences", [])]
    out = []
    for s in raw:
        s = norm(re.sub(r"</?[a-z]+>", "", s))      # sentence chunks mark objects <o>…</o>
        if BASHKIR_ONLY.search(s) or re.search(r"[A-Za-z↔]", s) or s.startswith("BA ") or re.search(r"[→=()\d①-⑳]", s) \
                or s.lstrip().startswith("-"):
            continue
        out.extend(p.strip() for p in s.split(" / ") if p.strip())
    return out


def guide_loans(data: Path = DATA) -> set[str]:
    """The guide's own list of Russian loans: read them with the Russian voice."""
    f = data / "guide.json"
    if not f.is_file():
        return set()
    return {norm(w).lower() for w in json.loads(f.read_text(encoding="utf-8")).get("russianLoans", [])}


def verb_forms(n: int, tenses=VERB_TENSES) -> list[str]:
    """Yes and no forms, 6 persons, of the first n Worksheet verbs (the user's own verb list),
    made by the ONE engine, so the clip text is exactly what the Worksheet's buttons say."""
    if n <= 0:
        return []
    sys.path.insert(0, str(ROOT / "tools"))
    import tatar_verbs as T
    verbs = [v for v in T.load() if "worksheet" in v.get("src", [])][:n]
    out = []
    for v in verbs:
        for t in tenses:
            for neg in (False, True):
                for p in range(6):
                    f = T.form(v, t, p, neg)["form"]
                    if f:
                        out.append(f)
    return out


def collect(data: Path = DATA, verbs: int = 0) -> list[str]:
    """Every Tatar text in Tatar Mind's data: words, verbs, lines, drills, chains, seals,
    the Grammar guide's Tatar strings, and (with verbs > 0) Worksheet verb forms."""
    out: list[str] = []
    for f in sorted(data.glob("*.json")):
        if f.name not in SKIP_FILES:
            walk(json.loads(f.read_text(encoding="utf-8")), out)
    out += guide_texts(data)
    out += verb_forms(verbs)
    seen, texts = set(), []
    for t in out:
        t = re.sub(r"\s*\([^)]*[A-Za-z][^)]*\)\s*$", "", t).strip(" -–—:;,")
        if " – " in t:          # station names "Кол Шәриф – Kul Sharif Mosque": keep the Tatar half
            t = t.split(" – ")[0].strip()
        if t and CYR.search(t) and not re.search(r"[A-Za-z]{3}", t) and key(t) not in seen:
            seen.add(key(t))
            texts.append(t)
    return texts


def gap_texts(palace: str, areas: list[str], seen: set[str]) -> list[str]:
    """Texts the apps can play with no clip yet, from tools/audio_gaps.py (one place decides)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import audio_gaps
    return [t for t in audio_gaps.missing(palace, set(areas) or None) if key(t) not in seen]


def save_index(index):
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def letters_page(texts, done):
    words = [t for t in texts if " " not in t and key(t) in done]
    rows = []
    for L in SPECIAL:
        ex = [w for w in words if L in w.lower()][:4]
        cells = "".join(f'<div class="w"><b>{w}</b><br><audio controls preload="none" src="{key(w)}.mp3"></audio></div>' for w in ex)
        rows.append(f'<section><h2>{L.upper()} {L}</h2><p>{LETTER_NOTES[L]}</p><div class="g">{cells or "<i>no word yet</i>"}</div></section>')
    (OUT / "letters.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Tatar letters by ear</title>
<style>body{{font:18px system-ui;max-width:900px;margin:2em auto;padding:0 1em}}h2{{font-size:32px;margin:.2em 0}}
.g{{display:flex;flex-wrap:wrap;gap:12px}}.w{{border:1px solid #ccc;border-radius:8px;padding:8px}}b{{font-size:22px}}</style>
<h1>Tatar letters by ear</h1><p>Each word was read by the MMS Tatar voice with the letter swap. Listen for the letter
in bold; if it sounds wrong, note the word so we can try the fine-tuned voice.</p>{''.join(rows)}""", encoding="utf-8")


def push_chunk(n_done: int, total: int):
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    if branch in ("main", "master"):
        sys.exit("refusing to push clips to main: switch to the project branch first")
    # the offline page lists which words have clips: rebuild it so the health check stays green
    subprocess.run([sys.executable, str(ROOT / "tools" / "build_explorer.py")], cwd=ROOT, check=True)
    subprocess.run(["git", "add", str(OUT), str(ROOT / "explorer" / "data.js")], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", f"Tatar MMS clips: {n_done} of {total}"], cwd=ROOT, check=False)
    for attempt in range(4):
        if subprocess.run(["git", "push", "-q", "-u", "origin", branch], cwd=ROOT).returncode == 0:
            print(f"  pushed {n_done}/{total} to {branch}")
            return
        time.sleep(2 ** (attempt + 1))
    print("  push failed 4 times; clips are safe on disk, push later")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=500)
    ap.add_argument("--hours", type=float, default=3.0)
    ap.add_argument("--push", action="store_true", help="commit and push each chunk")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-crisp", action="store_true", help="turn off beats/stop/silence for endings")
    ap.add_argument("--no-russian", action="store_true", help="read everything with the Tatar voice")
    ap.add_argument("--verbs", type=int, default=60,
                    help="also record present, past and future forms (yes/no, 6 persons) of the first N Worksheet verbs; 0 = none")
    ap.add_argument("--gaps", nargs="*", metavar="AREA",
                    help="also record every text the apps can play that has no clip yet (tools/audio_gaps.py); "
                         "no AREA = palace walk, Streamlit rooms, verbs, grammar; or name areas, e.g. dictionary")
    ap.add_argument("--numbers", action="store_true",
                    help="only re-record clips whose text has digits and was read before numbers were spelled out")
    a = ap.parse_args(argv)
    texts = collect(verbs=a.verbs)
    if a.gaps is not None:
        texts += gap_texts("tatar", a.gaps, {key(t) for t in texts})
    OUT.mkdir(parents=True, exist_ok=True)
    idx_f = OUT / "index.json"
    index = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else {}
    # done = the mp3 exists AND the index knows its text (the browser page finds clips by text);
    # an mp3 left without an index entry (window closed mid-chunk) is simply made again
    todo = [t for t in texts if not ((OUT / f"{key(t)}.mp3").exists() and key(t) in index) or misread(index[key(t)])]
    if a.numbers:
        todo = [e["text"] for e in index.values() if misread(e)]
    print(f"{len(texts)} Tatar texts, {len(texts) - len(todo)} already recorded, {len(todo)} to go")
    russian = set() if a.no_russian else russian_words() | guide_loans()
    if a.list:
        rus = [t for t in texts if voice_for(t, russian) == "rus"]
        print(f"{len(rus)} read with the Russian voice: {', '.join(rus[:30])}")
        for t in texts[:40]:
            v = voice_for(t, russian)
            src = t if a.no_crisp else crisp(t)
            say = speakable(src, None) if v == "tat" else norm(src).lower()
            print(" ", v, t, "->", say)
        return
    if a.limit:
        todo = todo[: a.limit]
    if not todo:
        letters_page(texts, {p.stem for p in OUT.glob("*.mp3")})
        return
    import av
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    voices = {}

    def voice(name):
        if name not in voices:
            mid = a.model if name == "tat" else RUS_MODEL
            tok = AutoTokenizer.from_pretrained(mid)
            voices[name] = (tok, VitsModel.from_pretrained(mid).eval(), set(tok.get_vocab()))
            if name == "tat":
                missing = [b for b in SWAP.values() if b not in voices[name][2]]
                if missing:
                    print(f"note: this model's alphabet lacks {missing}; those sounds will be dropped")
        return voices[name]
    start, made = time.time(), 0
    for n, t in enumerate(todo, 1):
        if time.time() - start > a.hours * 3600:
            print(f"time cap of {a.hours} h reached; run again to go on")
            break
        v = voice_for(t, russian)
        tok, model, vocab = voice(v)
        rate = model.config.sampling_rate
        src = t if a.no_crisp else crisp(t)
        if v == "tat":
            say = speakable(src, vocab)
        else:
            say = " ".join("".join(c if c in vocab else " " for c in norm(src).lower()).split())
        if say:
            torch.manual_seed(0)  # same text, same clip
            with torch.no_grad():
                wav = model(**tok(say, return_tensors="pt")).waveform[0].numpy()
            if not a.no_crisp:
                wav = np.concatenate([wav, np.zeros(int(rate * 0.3), dtype=wav.dtype)])
            pcm = (np.clip(wav, -1, 1) * 32767).astype(np.int16)
            with av.open(str(OUT / f"{key(t)}.mp3"), "w", format="mp3") as c:
                s = c.add_stream("mp3", rate=rate)
                s.layout = "mono"
                fr = av.AudioFrame.from_ndarray(pcm[None, :], format="s16", layout="mono")
                fr.sample_rate = rate
                for p in s.encode(fr):
                    c.mux(p)
                for p in s.encode(None):
                    c.mux(p)
            index[key(t)] = {"text": t, "said": say, "voice": a.model if v == "tat" else RUS_MODEL,
                             "crisp": not a.no_crisp}
            if re.search(r"[\d½¼¾]", t):
                index[key(t)]["numbers"] = True
            made += 1
        if n % 25 == 0:
            print(f"  {n}/{len(todo)}  {t}")
        if n % a.chunk == 0 or n == len(todo):
            save_index(index)
            letters_page(texts, {p.stem for p in OUT.glob("*.mp3")})
            print(f"chunk done: {n}/{len(todo)} this run, {made} clips made, {time.time() - start:.0f} s")
            if a.push:
                push_chunk(len(index), len(texts))
            if (OUT / "STOP").exists():
                print("STOP file found: pausing. Delete it and run again to go on.")
                break
    save_index(index)
    print(f"done: {len(list(OUT.glob('*.mp3')))} clips in {OUT}; check by ear: {OUT / 'letters.html'}")


if __name__ == "__main__":
    main()
