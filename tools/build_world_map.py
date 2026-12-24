"""Wide offline map for the ☮️ Peace atlas (explorer/map/world-map.js): Türkiye to Siberia, no web tiles.

The Volga map (tools/build_map.py) only shows Bashkortostan, Tatarstan and their neighbours. The Peace
atlas pins walks from Istanbul to Tomsk, so it needs whole countries. Same idea and the same public-domain
source: Natural Earth, rounded so the file stays small (finer inside the window, coarser outside).

Usage: python tools/build_world_map.py <folder with the Natural Earth geojson files>
Sources (download once into that folder), from
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/
  ne_50m_admin_0_countries.geojson
  ne_50m_rivers_lake_centerlines.geojson
  ne_50m_lakes.geojson
Idempotent: the same sources give the same file.

Crimea: Natural Earth's default file draws who controls a place, so it puts Crimea inside Russia. Most
countries and the UN General Assembly (resolution 68/262) treat it as part of Ukraine. On a peace map we
draw it as its own neutral shape with a dashed edge, inside neither, and the map's credit says so.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "explorer" / "map" / "world-map.js"
BOX = (24.0, 35.0, 90.0, 62.0)  # west, south, east, north: Istanbul to Tomsk, Sinop to Novgorod
HOME = {"RUS": "russian", "TUR": "turkish"}
LABEL = {"RUS": "Россия", "TUR": "Türkiye"}
RIVERS = {"Volga": "Волга · Иҙел / Идел", "Kama": "Кама · Чулман", "Belaya": "Ағиҙел (Belaya)",
          "Ob": "Обь", "Irtysh": "Иртыш", "Tom": "Томь", "Ural": "Яйыҡ · Урал", "Don": "Дон",
          "Kizilirmak": "Kızılırmak", "Euphrates": "Fırat", "Tigris": "Dicle", "Sakarya": "Sakarya"}


def inside(p, pad=0.0):
    return BOX[0] - pad <= p[0] <= BOX[2] + pad and BOX[1] - pad <= p[1] <= BOX[3] + pad


def ring(r):
    """Round a ring: 2 decimals inside the window, 0 outside (keeps Russia's far east as a rough edge)."""
    out = []
    for p in r:
        q = [round(p[0], 2), round(p[1], 2)] if inside(p, 3) else [round(p[0]), round(p[1])]
        if not out or out[-1] != q:
            out.append(q)
    return out if len(out) > 3 else None


def poly(coords):
    rings = [ring(r) for r in coords]
    if not rings[0] or not any(inside(p, 6) for p in rings[0]):
        return None
    return [r for r in rings if r]


def line(coords):
    runs, cur = [], []
    for p in coords:
        if inside(p, 0.5):
            q = [round(p[0], 2), round(p[1], 2)]
            if not cur or cur[-1] != q:
                cur.append(q)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def load(folder, name):
    path = folder / f"{name}.geojson"
    if not path.is_file():
        sys.exit(f"missing {path}: download it from Natural Earth (see the top of this file)")
    return json.loads(path.read_text(encoding="utf-8"))["features"]


def is_crimea(part):
    """The Crimean peninsula as Natural Earth draws it: a polygon whose centre is on the peninsula."""
    ring = part[0]
    cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    return 32.3 < cx < 36.8 and 44.3 < cy < 46.3


def build(folder):
    countries, crimea = [], []
    for f in load(folder, "ne_50m_admin_0_countries"):
        g, pr = f["geometry"], f["properties"]
        parts = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        if pr["ADM0_A3"] in ("RUS", "UKR"):
            crimea += [p for p in parts if is_crimea(p)]
            parts = [p for p in parts if not is_crimea(p)]
        polys = [x for x in (poly(c) for c in parts) if x]
        if polys:
            a3 = pr["ADM0_A3"]
            countries.append({"type": "Feature", "properties": {"name": LABEL.get(a3, pr["NAME"]), "en": pr["NAME"], "home": HOME.get(a3, "")},
                              "geometry": {"type": "MultiPolygon", "coordinates": polys}})
    assert len(crimea) == 1, f"expected Crimea as one shape, found {len(crimea)}"
    countries.append({"type": "Feature", "properties": {"name": "Крым · Qırım", "en": "Crimea", "home": "", "disputed": True},
                      "geometry": {"type": "MultiPolygon", "coordinates": [poly(crimea[0])]}})
    countries.sort(key=lambda f: f["properties"]["en"])
    rivers = {}
    for f in load(folder, "ne_50m_rivers_lake_centerlines"):
        n, g = f["properties"].get("name"), f["geometry"]
        if n not in RIVERS or not g:
            continue
        for ln in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
            rivers.setdefault(n, []).extend(line(ln))
    river_feats = [{"type": "Feature", "properties": {"name": RIVERS[n], "en": n},
                    "geometry": {"type": "MultiLineString", "coordinates": rivers[n]}} for n in RIVERS if rivers.get(n)]
    lakes = []
    for f in load(folder, "ne_50m_lakes"):
        g = f["geometry"]
        parts = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        polys = [x for x in (poly(c) for c in parts) if x]
        if polys:
            lakes.append({"type": "Feature", "properties": {"name": f["properties"].get("name") or ""},
                          "geometry": {"type": "MultiPolygon", "coordinates": polys}})
    lakes.sort(key=lambda f: (f["properties"]["name"], json.dumps(f["geometry"])[:80]))
    geo = {"box": list(BOX), "countries": countries, "rivers": river_feats, "lakes": lakes}
    return ("/* Türkiye, Russia and their neighbours with the main rivers, from Natural Earth (public domain,\n"
            "   naturalearthdata.com), made by tools/build_world_map.py for the Peace atlas. Offline: no web tiles. */\n"
            "window.BASHTAT_WORLD = " + json.dumps(geo, ensure_ascii=False, separators=(",", ":")) + ";\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = build(pathlib.Path(sys.argv[1]))
    OUT.write_text(text, encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(text) // 1024} KB")


if __name__ == "__main__":
    main()
