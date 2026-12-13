"""Offline map outlines for BashTat (explorer/map/volga-map.js): no web tiles, works behind a VPN.

Same idea as Diwa ng Tahanan's Mapa (app/web/map/ph-map.js): Natural Earth (public domain)
shapes, rounded to 3 decimals, put into one JS file that sets window.BASHTAT_GEO.

Usage: python tools/build_map.py <folder with the Natural Earth geojson files>
Sources (download once into that folder), all from
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/
  ne_50m_admin_1_states_provinces.geojson   republics and oblasts
  ne_10m_rivers_lake_centerlines.geojson    Volga, Kama, Agidel (Belaya) ...
  ne_10m_lakes.geojson                      Kuybyshev and Nizhnekamsk reservoirs
Idempotent: the same sources give the same file. The places (cities, landmarks) are NOT here:
they live in app/data/<palace>/ and reach the page through explorer/data.js.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "explorer" / "map" / "volga-map.js"
BOX = (44.0, 49.5, 64.5, 60.5)  # west, south, east, north: the Volga-Ural window
HOME = {"Bashkortostan": "bashkir", "Tatarstan": "tatar"}
NEIGHBOURS = ["Orenburg", "Chelyabinsk", "Sverdlovsk", "Perm'", "Udmurt", "Kirov", "Mariy-El", "Chuvash",
              "Ul'yanovsk", "Samara", "Kurgan", "Nizhegorod", "Mordovia", "Penza", "Saratov", "Komi"]
# Natural Earth name -> name shown on the map (Bashkir / Tatar / Russian where we know it)
LABEL = {"Bashkortostan": "Башҡортостан", "Tatarstan": "Татарстан"}
RIVERS = {"Volga": "Волга · Иҙел / Идел", "Kama": "Кама · Чулман", "Belaya": "Ағиҙел · Агидел (Belaya)",
          "Vyatka": "Вятка", "Ural": "Яйыҡ · Урал", "Chusovaya": "Чусовая", "Sura": "Сура"}


def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 3), round(c[1], 3)]


def inside(p):
    return BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]


def clip_line(line):
    """Split a line into the runs that stay inside BOX (one point of margin each side)."""
    runs, cur = [], []
    for i, p in enumerate(line):
        near = inside(p) or (i + 1 < len(line) and inside(line[i + 1])) or (i and inside(line[i - 1]))
        if near:
            if not cur or cur[-1] != p:
                cur.append(p)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def bbox_hits(coords):
    flat = []

    def walk(c):
        if isinstance(c[0], (int, float)):
            flat.append(c)
        else:
            for x in c:
                walk(x)
    walk(coords)
    return any(inside(p) for p in flat)


def load(folder, name):
    path = folder / f"{name}.geojson"
    if not path.is_file():
        sys.exit(f"missing {path}: download it from Natural Earth (see the top of this file)")
    return json.loads(path.read_text(encoding="utf-8"))["features"]


def build(folder):
    regions = []
    adm1 = {f["properties"]["name"]: f for f in load(folder, "ne_50m_admin_1_states_provinces")
            if f["properties"].get("adm0_a3") == "RUS"}
    for name in list(HOME) + NEIGHBOURS:
        if name not in adm1:
            sys.exit(f"{name} is not in Natural Earth admin-1 any more")
        g = adm1[name]["geometry"]
        regions.append({"type": "Feature", "properties": {"name": LABEL.get(name, name), "en": name, "home": HOME.get(name, "")},
                        "geometry": {"type": g["type"], "coordinates": rnd(g["coordinates"])}})
    rivers = {}
    for f in load(folder, "ne_10m_rivers_lake_centerlines"):
        n, g = f["properties"].get("name"), f["geometry"]
        if n not in RIVERS or not g:
            continue
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for line in lines:
            rivers.setdefault(n, []).extend(clip_line(rnd(line)))
    missing = set(RIVERS) - set(rivers)
    if missing:
        sys.exit(f"rivers not found in Natural Earth: {sorted(missing)}")
    river_feats = [{"type": "Feature", "properties": {"name": RIVERS[n], "en": n},
                    "geometry": {"type": "MultiLineString", "coordinates": rivers[n]}} for n in RIVERS]
    lakes = []
    for f in load(folder, "ne_10m_lakes"):
        g = f["geometry"]
        if g and bbox_hits(g["coordinates"]):
            lakes.append({"type": "Feature", "properties": {"name": f["properties"].get("name") or ""},
                          "geometry": {"type": g["type"], "coordinates": rnd(g["coordinates"])}})
    lakes.sort(key=lambda f: (f["properties"]["name"], json.dumps(f["geometry"])[:80]))
    geo = {"box": list(BOX), "regions": regions, "rivers": river_feats, "lakes": lakes}
    return ("/* Bashkortostan, Tatarstan and their neighbours, main rivers and reservoirs, from Natural Earth\n"
            "   (public domain, naturalearthdata.com), made by tools/build_map.py. Offline map: no web tiles. */\n"
            "window.BASHTAT_GEO = " + json.dumps(geo, ensure_ascii=False, separators=(",", ":")) + ";\n")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = build(pathlib.Path(sys.argv[1]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(text) // 1024} KB")


if __name__ == "__main__":
    main()
