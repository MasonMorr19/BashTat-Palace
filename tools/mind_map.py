"""Draw the BashTat mind maps: everything already built (every station and Perch, with word counts)
next to the planned places in app/data/shared/mind_map.json.

    python3 tools/mind_map.py            # writes docs/mind-maps.html
    python3 tools/mind_map.py --out X    # writes X instead

Built places come from explorer/data.js, so run tools/build_explorer.py first. When a planned place is
built, take it out of mind_map.json: the built side of the map picks it up on its own.
"""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "app" / "data" / "shared" / "mind_map.json"
NAMES = {"bashkir": "🦅 Bashkort Mind", "tatar": "🕌 Tatar Mind", "turkish": "🌹 Turkish Mind", "russian": "🌲 Russian Mind"}
COLOUR = {"bashkir": "#1f6f5c", "tatar": "#2b6c8f", "turkish": "#b0263c", "russian": "#4a6a2a"}
PALETTE = ["#1f6f5c", "#2f6aa1", "#b35c1e", "#5a4a9c", "#a12f4b", "#8a6d1e", "#2f7a4a", "#a5512a", "#2b6c8f", "#6b4fa0"]
GREY = "#8a8a8a"
ROW = 34


def load_data():
    s = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(s[s.index("{"):s.rindex("}") + 1])


def esc(s):
    return html.escape(str(s))


def short(s, n=44):
    return s if len(s) <= n else s[:n - 1] + "…"


def perch_words(x):
    return sum(len(r.get("words") or []) for r in x.get("rooms") or [])


def built_branches(wings):
    """One branch per wing; its leaves are the wing's stations and Perches with word counts."""
    out = []
    for i, w in enumerate(wings):
        leaves = [(short(s["title"]), f"station · {len(s['words'])} words", "station") for s in w["stations"]]
        leaves += [(short(x.get("name") or x["id"]), f"Perch · {perch_words(x)} words", "perch") for x in w.get("pook") or []]
        words = sum(len(s["words"]) for s in w["stations"]) + sum(perch_words(x) for x in w.get("pook") or [])
        out.append((short(w["name"], 30), PALETTE[i % len(PALETTE)], leaves, words))
    return out


def svg(centre, sub, colour, branches, label):
    """Centre on the left, branches in the middle, leaves on the right (names, then a note column)."""
    rows = sum(max(1, len(b[2])) for b in branches) + len(branches) - 1
    W, H = 1300, 50 + rows * ROW
    out = []

    def t(x, y, s, size=13, weight="400", anchor="start", fill="currentColor"):
        out.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{esc(s)}</text>')
    cx, cy, y = 120, H / 2, 34
    for name, col, leaves, _ in branches:
        ys = [y + i * ROW for i in range(max(1, len(leaves)))]
        ry = (ys[0] + ys[-1]) / 2
        out.append(f'<path d="M{cx + 76},{cy} C{cx + 180},{cy} 270,{ry} 340,{ry}" stroke="{col}" stroke-width="4" fill="none"/>')
        for (nm, note, kind), py in zip(leaves, ys):
            dash = ' stroke-dasharray="5 4"' if kind in ("village", "perch") else ""
            star = kind.startswith("yours")
            out.append(f'<path d="M560,{ry} C610,{ry} 610,{py} 660,{py}" stroke="{col}" stroke-width="2"{dash} fill="none" opacity=".7"/>')
            hollow = kind in ("village", "perch", "yours-village")
            out.append(f'<circle cx="670" cy="{py}" r="6" fill="{"white" if hollow else col}" stroke="{col}" stroke-width="2"/>')
            t(684, py + 5, ("★ " if star else "") + nm, 13.5, "700")
            t(1010, py + 5, note, 12.5, "400", "start", "#777")
        out.append(f'<rect x="340" y="{ry - 17:.0f}" width="220" height="34" rx="17" fill="{col}"/>')
        t(450, ry + 5, name, 13, "700", "middle", "white")
        y = ys[-1] + 2 * ROW
    out.insert(0, f'<circle cx="{cx}" cy="{cy}" r="76" fill="{colour}" opacity=".12"/><circle cx="{cx}" cy="{cy}" r="76" fill="none" stroke="{colour}" stroke-width="3"/>')
    t(cx, cy - 4, centre, 15, "800", "middle")
    t(cx, cy + 16, sub, 12.5, "400", "middle", "#555")
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}" style="max-width:100%;height:auto">' + "".join(out) + "</svg>"


def river(road, names):
    stops = road["stops"]
    W, H, x0, step = 1300, 190, 60, (1300 - 120) / (len(stops) - 1)
    out = [f'<path d="M{x0},95 ' + " ".join(f"L{x0 + i * step:.0f},{95 + (18 if i % 2 else -18)}" for i in range(1, len(stops))) + '" stroke="#3a7ca5" stroke-width="10" fill="none" stroke-linejoin="round" opacity=".35"/>']
    for i, (nm, pal, kind) in enumerate(stops):
        x, y = x0 + i * step, 95 + (18 if i % 2 else -18)
        col = GREY if kind == "have" else COLOUR[pal]
        out.append(f'<circle cx="{x:.0f}" cy="{y}" r="9" fill="{"white" if kind == "idea" else col}" stroke="{col}" stroke-width="3"/>')
        ty = y - 22 if i % 2 == 0 else y + 34
        for j, part in enumerate(nm.split(" ", 1) if " " in nm and not nm.startswith(("Lake", "Яр", "Түбән")) else [nm]):
            out.append(f'<text x="{x:.0f}" y="{ty + j * 15 - (15 if i % 2 == 0 and " " in nm and not nm.startswith(("Lake", "Яр", "Түбән")) else 0):.0f}" font-size="12.5" font-weight="{700 if j == 0 else 400}" text-anchor="middle" fill="currentColor">{esc(("★ " if kind == "yours" and j == 0 else "") + part)}</text>')
    out.append('<text x="60" y="180" font-size="12" fill="#777">Ağiҙel (Belaya)</text><text x="650" y="180" font-size="12" fill="#777" text-anchor="middle">Kama</text><text x="1240" y="180" font-size="12" fill="#777" text-anchor="end">Idel (Volga)</text>')
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(road["title"])}" style="max-width:100%;height:auto">' + "".join(out) + "</svg>"


def page(data, plan):
    tabs, secs, totals = [], [], []
    shared = None
    for p in data["palaces"]:
        pid, col = p["id"], COLOUR[p["id"]]
        own = [w for w in p["wings"] if not w.get("illustrated")]
        if shared is None:
            shared = [w for w in p["wings"] if w.get("illustrated")]
        built = built_branches(own)
        words = sum(b[3] for b in built)
        pl = plan["palaces"].get(pid, {})
        new = [(short(r["region"], 30), r["colour"], [(short(x["name"], 40), x["note"], ("yours-" if x["kind"] == "yours" else "") + x["type"].replace("town", "town")) for x in r["places"]], 0) for r in pl.get("regions", [])]
        n_new = sum(len(b[2]) for b in new)
        n_st = sum(len(w["stations"]) for w in own)
        n_pk = sum(len(w.get("pook") or []) for w in own)
        totals.append(f"<tr><th>{esc(NAMES[pid])}</th><td>{len(own)}</td><td>{n_st}</td><td>{n_pk}</td><td>{words}</td><td>{n_new}</td></tr>")
        tabs.append(f'<a href="#{pid}" style="border-color:{col}">{esc(NAMES[pid])}</a>')
        body = f'<section id="{pid}"><h2 style="color:{col}">{esc(NAMES[pid])}</h2>'
        if built:
            body += (f"<h3>What's built: {len(own)} loci, {n_st} stations, {n_pk} Perches, {words} words</h3>"
                     f'<figure>{svg(NAMES[pid], f"{words} words", col, built, NAMES[pid] + ": every built locus with its stations and Perches")}'
                     "<figcaption>Every locus (middle) with its stations (solid dots) and Perches (dashed), each with its word count.</figcaption></figure>")
        else:
            body += "<p>This palace has no places of its own yet: it walks the shared walks below.</p>"
        if new:
            body += (f"<h3>What's next: {n_new} places</h3><p>{esc(pl.get('intro', ''))} Every walk still ends on <b>{esc(pl.get('peace', ''))}</b>.</p>"
                     f'<figure>{svg(NAMES[pid], "next places", col, new, NAMES[pid] + ": planned places by region")}'
                     "<figcaption>★ = on your own list. Solid dots = towns that would become stations; hollow = villages and sites that would become Perches. Facts are checked in two sources when built.</figcaption></figure>")
        secs.append(body + "</section>")
    sb = built_branches(shared)
    sw = sum(b[3] for b in sb)
    tabs.append('<a href="#shared" style="border-color:#555">🚶 Shared walks</a><a href="#river" style="border-color:#3a7ca5">🌊 River road</a>')
    secs.append(f'<section id="shared"><h2>🚶 Shared walks (all four languages): {sw} words</h2><p>Every picture here holds two words, recorded in Bashkort, Tatar, Turkish and Russian.</p>'
                f'<figure>{svg("🚶 Shared walks", f"{sw} words", "#555", sb, "The three shared walks with their places")}<figcaption>The three walks every palace shares, with each place and its words.</figcaption></figure></section>')
    road = plan["river_road"]
    secs.append(f'<section id="river"><h2>🌊 {esc(road["title"])}</h2><p>{esc(road["note"])} ★ = on your list; hollow = idea.</p><figure>{river(road, NAMES)}<figcaption>{esc(road["title"])}</figcaption></figure></section>')
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BashTat mind maps: built and next</title>
<style>body{{font-family:system-ui,sans-serif;margin:0;padding:24px;color:#222;background:#fbfaf6;line-height:1.5}} main{{max-width:1500px;margin:auto}}
nav{{position:sticky;top:0;background:#fbfaf6;padding:10px 0;z-index:2;display:flex;flex-wrap:wrap;gap:8px}} nav a{{border:2px solid;border-radius:20px;padding:6px 14px;text-decoration:none;color:inherit;font-weight:600}}
section{{scroll-margin-top:70px;margin-top:28px}} figure{{margin:12px 0;background:#fff;border-radius:16px;padding:12px;box-shadow:0 2px 10px #0001}} figcaption{{color:#555;font-size:14px;padding:6px 10px}}
table{{border-collapse:collapse;background:#fff}} th,td{{text-align:left;padding:8px 14px;border-bottom:1px solid #eee}}
@media (prefers-color-scheme:dark){{body,nav{{background:#161616;color:#eee}} figure,table{{background:#222}} th,td{{border-color:#333}}}}</style></head>
<body><main><h1>BashTat mind maps: what's built and what's next</h1>
<p>Each palace has two maps: everything already built (every locus, station and Perch, with its words), and the places planned next. Made by <code>tools/mind_map.py</code> from the app's own data, so the built side always matches the app.</p>
<table><tr><th>Palace</th><th>Loci</th><th>Stations</th><th>Perches</th><th>Words in places</th><th>Planned</th></tr>{"".join(totals)}</table>
<nav>{"".join(tabs)}</nav>{"".join(secs)}</main></body></html>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs" / "mind-maps.html"))
    a = ap.parse_args()
    Path(a.out).write_text(page(load_data(), json.loads(PLAN.read_text(encoding="utf-8"))), encoding="utf-8")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
