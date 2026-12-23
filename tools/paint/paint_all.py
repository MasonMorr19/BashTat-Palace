"""Paint every missing picture of the four Minds, offline, one after another, with a progress line.

    python tools/paint/paint_all.py                 # all palaces, only pictures not made yet
    python tools/paint/paint_all.py --palace tatar  # one palace
    python tools/paint/paint_all.py --only russian-book_  # only ids that start like this
    python tools/paint/paint_all.py --passes 3      # paint, then redraw gently twice and show the third
    python tools/paint/paint_all.py --limit 5       # a short test

Double-click paint_all.bat for a window you can watch. It uses the same offline painter as the
paint app (stabilityai/sd-turbo on this PC's NVIDIA card or processor, from the Hugging Face cache; no internet)
and the same prompts (app/data/paint/prompts.json), so a picture made here and one made in the
paint app are the same. Pictures you already made (or repainted by hand) are never overwritten.

To pause: double-click stop_painting.bat (it stops after the current picture). Run again to carry
on; it starts where it stopped. A live gallery (palaces/painting_now.html) opens in your browser:
the picture being painted with its prompt, then every finished picture, newest first. Pictures go to palaces/<palace>/pictures/<id>.jpg, where the
palace walk (Streamlit and the browser page) shows them at each station and pook room.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paint  # noqa: E402

STOP = paint.ROOT / "palaces" / "STOP_PAINT"
LIVE = "palaces/painting_now.html"


def live_page(items: list, now: dict | None, line: str, *, action="Painting", output=LIVE) -> Path:
    """Write the live gallery (palaces/painting_now.html, reloads every 5 s): the picture being
    painted with its prompt, then every finished picture, newest first. Works offline."""
    root = paint.ROOT / "palaces"
    made = []
    for it in items:
        f = root / it["palace"] / "pictures" / f"{it['id']}.jpg"
        if f.is_file():
            made.append((f.stat().st_mtime, it))
    made.sort(key=lambda x: -x[0])
    e = html.escape

    def tracks(item):
        return "".join(
            f"<h3>{e(en)}</h3>" + "".join(
                f'<button data-src="{e(src)}"><small>{e(lang.title())}</small> ▶ {e(word)}</button>'
                for lang, word, src in group if (root / src).is_file())
            for en, group in item.get("tracks", {}).items())

    nature = any(it.get("tracks") for it in items)
    title = "Illustrated walks · four voices" if nature else "BashTat painting"
    cards = "".join(
        f'<figure><img src="{e(it["palace"])}/pictures/{e(it["id"])}.jpg?{int(t)}" loading="lazy" alt="{e(it["title"])}">'
        f'<figcaption><b>{e(it["title"])}</b>{tracks(it)}</figcaption></figure>'
        for t, it in made)
    head = (f'<div class="now"><div class="spin"></div><div><h2>{e(action)} now: {e(now["title"])}</h2>'
            f'<p>{e(now["palace"].title())} · {e(now["kind"])} · <i>{e(now["prompt"])}</i></p></div></div>'
            if now else "")
    refresh = '<meta http-equiv="refresh" content="5">' if now else ""
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{refresh}<title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;background:#f6f1e7;margin:0;padding:20px 28px;color:#222}}
h1{{margin:0 0 6px}} .line{{color:#555;margin:0 0 14px}}
.now{{display:flex;gap:16px;align-items:center;background:#fff;border-left:6px solid #c0392b;border-radius:12px;padding:14px 18px;margin-bottom:18px;box-shadow:0 2px 8px #0002}}
.now h2{{margin:0 0 4px;font-size:1.25em}} .now p{{margin:0}}
.spin{{width:34px;height:34px;border:5px solid #eee;border-top-color:#c0392b;border-radius:50%;animation:s 1s linear infinite;flex:none}}
@keyframes s{{to{{transform:rotate(360deg)}}}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}}
figure{{margin:0;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 6px #0002}}
figure img{{width:100%;display:block;aspect-ratio:1}} figcaption{{padding:8px 10px;font-size:.9em}}
figure:first-child{{outline:3px solid #d4a017}}
button{{font:inherit;width:100%;text-align:right;cursor:pointer;color:#154f40;background:#f5faf7;border:0;padding:9px;margin:2px 0;border-radius:5px}}
button:hover,button:focus{{background:#dceee7}} small{{float:left}} h3{{margin:12px 0 4px;color:#674721}}</style></head><body>
<h1>🎨 {title}</h1><p class="line">{e(line)}</p>{head}
<div class="grid">{cards}</div>
<audio id="voice"></audio><script>
document.addEventListener('click', function(event) {{
  const button = event.target.closest('button[data-src]');
  if (!button) return;
  const voice = document.getElementById('voice');
  voice.src = button.dataset.src;
  voice.play().catch(() => button.title = "Recording unavailable");
}});
</script></body></html>"""
    out = paint.ROOT / output
    out.write_text(page, encoding="utf-8")
    return out


def todo(items: list, palace: str | None) -> list:
    out = []
    for it in items:
        if palace and it["palace"] != palace:
            continue
        if not (paint.ROOT / "palaces" / it["palace"] / "pictures" / f"{it['id']}.jpg").is_file():
            out.append(it)
    return out


REPAINT = paint.ROOT / "palaces" / "repaint.json"


def repaint_list(items: list, palace: str | None) -> list:
    """Pictures you ticked in Settings > Pictures (palaces/repaint.json), each with your note."""
    if not REPAINT.is_file():
        return []
    by_id = {it["id"]: it for it in items}
    out = []
    for r in json.loads(REPAINT.read_text(encoding="utf-8")):
        it = by_id.get(r.get("id"))
        if it and (not palace or it["palace"] == palace):
            out.append(it | {"note": r.get("note", ""), "repaint": True})
    return out


def drop_from_repaint(pid: str):
    if REPAINT.is_file():
        rows = [r for r in json.loads(REPAINT.read_text(encoding="utf-8")) if r.get("id") != pid]
        REPAINT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


def hm(seconds: float) -> str:
    m = int(seconds // 60)
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--palace", choices=["bashkir", "tatar", "turkish", "russian"])
    ap.add_argument("--only", default="", help="paint only pictures whose id starts with this")
    ap.add_argument("--passes", type=int, choices=[1, paint.PASSES], default=1,
                    help="3 = redraw each picture gently twice more, made ones too; every version is kept")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    data = json.loads(paint.PROMPTS.read_text(encoding="utf-8"))
    total = [i for i in data["items"] if not a.palace or i["palace"] == a.palace]
    again = repaint_list(data["items"], a.palace)
    left = again + [it for it in todo(data["items"], a.palace) if it["id"] not in {x["id"] for x in again}]
    if a.passes > 1:  # pictures already made, but not refined yet
        queued = {x["id"] for x in left}
        index = {p: paint.read_index(p) for p in {i["palace"] for i in total}}
        left += [it | {"made": True} for it in total if it["id"] not in queued
                 and index[it["palace"]].get(it["id"], {}).get("passes", 1) < a.passes]
    if a.only:
        left = [it for it in left if it["id"].startswith(a.only)]
    if a.limit:
        left = left[:a.limit]
    print(f"BashTat paint: {len(total) - len(todo(data['items'], a.palace))} of {len(total)} pictures made; "
          f"painting {len(left)} now (offline, {paint.LOCAL}, {a.passes} pass{'es' if a.passes > 1 else ''} each), {len(again)} of them repaints you asked for.")
    if not left:
        print("Nothing to paint. All pictures are made.")
        return
    STOP.unlink(missing_ok=True)
    first = live_page(data["items"], left[0], "Loading the painter (about a minute the first time)...")
    if "--no-browser" not in (argv or sys.argv[1:]) and not a.limit:
        import webbrowser
        webbrowser.open(first.as_uri())
        print(f"Live gallery: {first} (reloads every 5 s)")
    print("Loading the painter (about a minute the first time)...")
    times = []
    for n, it in enumerate(left, 1):
        if STOP.is_file():
            STOP.unlink(missing_ok=True)
            live_page(data["items"], None, f"Paused after {n - 1} pictures. Run paint_all.bat again to carry on.")
            print("Paused (stop_painting.bat). Run paint_all.bat again to carry on.")
            return
        if n > 1:
            live_page(data["items"], it, line)
        idx = paint.read_index(it["palace"])
        prompt = idx.get(it["id"], {}).get("prompt", it["prompt"])
        if it.get("note"):  # your words from Settings > Pictures, e.g. "six minarets, blue tiles inside"
            prompt = f"{prompt}, {it['note']}"
        t0 = time.time()
        if not it.get("made"):
            paint.paint(it, prompt, "local", bool(it.get("repaint")), data["style"], data["negative"])
        if a.passes > 1:
            paint.refine(it, data["style"])
        if it.get("repaint"):
            drop_from_repaint(it["id"])
        times.append(time.time() - t0)
        avg = sum(times[-10:]) / len(times[-10:])
        line = f"{n:,} of {len(left):,} done | {avg:.0f} s a picture | about {hm(avg * (len(left) - n))} left"
        print(f"{line} | {it['palace']}: {it['title']}", flush=True)
    live_page(data["items"], None, f"Done: all {len(left):,} pictures painted.")
    print("done: every picture is painted. Open the palace walk to see them.")


if __name__ == "__main__":
    main()
