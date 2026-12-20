#!/usr/bin/env python3
"""playlists/*.m3u -> app/data/world/channels.json (the "World TV" room).

The .m3u files are the one source of truth: they open straight in VLC, and
the live-subtitle tool reads them (--playlist). This script turns them into
channel cards for the app, adds the result of the last stream check
(playlists/stream_status.json, written on the laptop by check_streams.py),
and is idempotent. `--check` fails if the cards are out of date.

Marks in channel names (Free-TV convention): Ⓖ geo-blocked outside the
country, Ⓢ not on 24/7, Ⓨ a YouTube page; YouTube and /iframe/ links become web-page cards (not streams), "?" = name guessed.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYLISTS = ROOT / "playlists"
OUT = ROOT / "app" / "data" / "world" / "channels.json"
STATUS = PLAYLISTS / "stream_status.json"

# Spoken language by group; a few channels differ (set by name below).
GROUP_LANG = {"Bashkortostan": "ru, ba", "Urals": "ru", "Sakha (Yakutia)": "sah, ru",
              "Smotrim (VGTRK)": "ru", "Russia (unknown)": "ru", "Romania": "ro",
              "Moldova": "ro, ru", "Egypt": "ar", "Czech Republic": "cs", "Cyprus": "el"}
NAME_LANG = {"JOJ Family": "sk", "BRT": "tr", "Ada TV": "tr", "Kıbrıs": "tr", "Kanal T": "tr", "TV 2020": "tr"}
ORDER = ["russia-turkic", "world-cyprus", "world-romania", "world-moldova", "world-czech", "world-egypt"]
ATTR = re.compile(r'([\w-]+)="([^"]*)"')


def extinf_name(line: str) -> str:
    """The title after the first comma that is not inside a quoted attribute."""
    _, _, name = ATTR.sub("", line).partition(",")
    return name.strip()


def parse(path: Path) -> list[dict]:
    cards, info = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            info = dict(ATTR.findall(line)) | {"name": extinf_name(line)}
        elif line and not line.startswith("#") and info:
            cards.append(card(info, line, path.name))
            info = None
    return cards


def card(info: dict, url: str, source: str) -> dict:
    name, group = info["name"], info.get("group-title", "")
    lang = next((v for k, v in NAME_LANG.items() if k in name), info.get("tvg-language") or GROUP_LANG.get(group, ""))
    notes = []
    if "Ⓖ" in name:
        notes.append("geo-blocked outside its country (needs a VPN there)")
    if "Ⓢ" in name:
        notes.append("not on 24/7")
    if name.endswith("?"):
        notes.append("name guessed from the link")
    youtube = "youtube.com" in url or "/iframe/" in url  # a web player page, not a stream
    if url.startswith("http://"):
        notes.append("plain http")
    return {
        "name": name, "group": group, "lang": lang,
        "kind": "web page" if youtube else "stream",
        "description": "", "site": url if youtube else "", "stream": "" if youtube else url,
        "logo": info.get("tvg-logo", ""),
        "source": f"playlists/{source} " + ("(found by tools/find_media.py in iptv-org)" if source.startswith("found_")
                                            else "(sent by the user 2026-12-13)"),
        "status": "; ".join(notes) or "listed; play it to check",
    }


def build() -> list[dict]:
    status = json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}
    files = sorted(PLAYLISTS.glob("*.m3u"), key=lambda p: (ORDER.index(p.stem) if p.stem in ORDER else 99, p.name))
    cards = [c for f in files for c in parse(f)]
    for c in cards:
        s = status.get(c["stream"])
        if s:
            c["status"] = (f"{'plays' if s['ok'] else 'did not play'} on the laptop {s['checked']}"
                           + (f" ({s['note']})" if s.get("note") else "") + "; " + c["status"])
    return cards


def dump(cards) -> str:
    return json.dumps(cards, ensure_ascii=False, indent=1) + "\n"


def main(argv):
    text = dump(build())
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("app/data/world/channels.json is out of date: run python tools/build_channels.py")
            return 1
        print(f"app/data/world/channels.json matches playlists/ ({text.count('\"name\"')} channels)")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
