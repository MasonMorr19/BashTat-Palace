"""Find radio stations and podcasts in Tatar, Bashkir and Turkish: run it on the PC.

Why: TV links break (regional hosts don't resolve, some need a VPN), but radio streams and
podcast feeds are many, open and easy to check. This tool searches two open directories
IN EACH LANGUAGE'S OWN WORDS (татарча, башҡорт, türkçe ...), because a station or podcast
named only in its own language is missed by an English search:

  * radio-browser.info (open community radio directory, public API, no key):
    by language tag AND by native-language name words;
  * the Apple Podcasts search API (public, no key): native-language search terms, in the
    store of the country where the language lives (ru for Tatar/Bashkir, tr for Turkish);
  * iptv-org's open TV lists by language (tur, tat, bak) -> playlists/found_<lang>.m3u for VLC.

Every hit is then checked from THIS PC: a radio stream must answer with sound (HTTP 200 and an
audio content type), a podcast feed must hold at least one episode with an audio file. A hit is
labelled by the letters it is written in (ә ө ү җ ң һ = Tatar, ҙ ҫ ҡ ғ = Bashkir, ğ ı ş = Turkish),
so a Tatar show filed under "Russian" is still flagged.

    python tools/find_media.py            # search, check, write app/data/world/media_found.json
    python tools/find_media.py --no-check # search only (faster)

The Streamlit room "📻 Radio & podcasts" plays what was found. Nothing is downloaded: the
app plays the stream or the episode link straight from its owner.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app" / "data" / "world" / "media_found.json"
UA = {"User-Agent": "BashTat-media-finder/1.0 (study app; open directories)"}
RADIO_API = ["https://de1.api.radio-browser.info", "https://fi1.api.radio-browser.info",
             "https://at1.api.radio-browser.info"]

LANGS = {
    "tatar": {"tags": ["tatar"], "names": ["татар", "tatar", "тәртип", "болгар", "татарстан", "казан"],
              "pod_terms": ["татар", "татарча", "татар теле", "татарстан", "азатлык", "tatar"], "country": "ru"},
    "bashkir": {"tags": ["bashkir"], "names": ["башкорт", "башҡорт", "bashkort", "курай", "ашкадар", "юлдаш", "уфа"],
                "pod_terms": ["башҡорт", "башкорт", "башҡортса", "башкирский язык", "bashkir"], "country": "ru"},
    "turkish": {"tags": ["turkish"], "names": ["trt", "türkü", "radyo"],
                "pod_terms": ["türkçe öğren", "türkçe", "masal", "türkü", "tarih", "sohbet", "şiir"], "country": "tr"},
}
IPTV = {"tatar": "tat", "bashkir": "bak", "turkish": "tur"}   # iptv-org language playlists
IPTV_URL = "https://iptv-org.github.io/iptv/languages/{}.m3u"
NEWS = re.compile(r"news|haber|новост|хәбәр|хәбәр|24", re.I)
LETTERS = {"tatar": re.compile(r"[әөүҗңһӘӨҮҖҢҺ]"), "bashkir": re.compile(r"[ҙҫҡғҘҪҠҒ]"),
           "turkish": re.compile(r"[ğışĞİŞ]")}


def guess_lang(*texts: str) -> str:
    t = " ".join(x or "" for x in texts)
    if LETTERS["bashkir"].search(t):
        return "bashkir"
    if LETTERS["tatar"].search(t):
        return "tatar"
    if LETTERS["turkish"].search(t):
        return "turkish"
    return ""


def get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_json(path: str):
    for base in RADIO_API:
        try:
            return json.loads(get(base + path))
        except Exception as e:  # try the next mirror
            err = e
    print(f"  radio-browser unreachable: {err}")
    return []


def radio(lang: str, cfg: dict) -> list[dict]:
    rows = []
    for tag in cfg["tags"]:
        rows += get_json(f"/json/stations/bylanguage/{urllib.parse.quote(tag)}?hidebroken=true&order=votes&reverse=true&limit=150")
    for name in cfg["names"]:
        rows += get_json(f"/json/stations/byname/{urllib.parse.quote(name)}?hidebroken=true&limit=60")
    out, seen = [], set()
    for r in rows:
        url = r.get("url_resolved") or r.get("url")
        if not url or url in seen:
            continue
        seen.add(url)
        langs = (r.get("language") or "").lower()
        letters = guess_lang(r.get("name"), r.get("tags"))
        if lang not in langs and letters != lang and not any(n in (r.get("name") or "").lower() for n in cfg["names"][:2]):
            continue        # a name hit like "radyo" from another country: only keep it with the language
        out.append({"name": (r.get("name") or "").strip(), "lang": lang, "url": url,
                    "homepage": r.get("homepage", ""), "country": r.get("countrycode", ""),
                    "codec": r.get("codec", ""), "bitrate": r.get("bitrate", 0), "tags": r.get("tags", ""),
                    "votes": r.get("votes", 0), "directory_ok": bool(r.get("lastcheckok")),
                    "flag": "native-letters" if letters == lang else ""})
    return out


def podcasts(lang: str, cfg: dict) -> list[dict]:
    out, seen = [], set()
    for term in cfg["pod_terms"]:
        q = urllib.parse.urlencode({"media": "podcast", "term": term, "country": cfg["country"], "limit": 50})
        try:
            res = json.loads(get(f"https://itunes.apple.com/search?{q}")).get("results", [])
        except Exception as e:
            print(f"  podcast search '{term}' failed: {e}")
            continue
        for r in res:
            feed = r.get("feedUrl")
            if not feed or feed in seen:
                continue
            seen.add(feed)
            out.append({"title": r.get("collectionName", ""), "author": r.get("artistName", ""), "lang": lang,
                        "feed": feed, "page": r.get("collectionViewUrl", ""), "genre": r.get("primaryGenreName", ""),
                        "term": term, "episodes": [], "flag": ""})
    return out


def tv(lang: str) -> list[dict]:
    """iptv-org's open list of TV streams in this language (TV is strongest for Turkish)."""
    try:
        text = get(IPTV_URL.format(IPTV[lang])).decode("utf-8", "replace")
    except Exception as e:
        print(f"  iptv-org {lang}: {e}")
        return []
    out, name = [], ""
    for line in text.splitlines():
        if line.startswith("#EXTINF"):
            name = line.rsplit(",", 1)[-1].strip()
        elif line.startswith("http"):
            out.append({"name": name, "lang": lang, "url": line.strip(), "source": "iptv-org",
                        "news": bool(NEWS.search(name))})
    return out


def check_tv(s: dict) -> dict:
    try:
        with urllib.request.urlopen(urllib.request.Request(s["url"], headers=UA), timeout=12) as r:
            head = r.read(2048)
        s["ok"] = head.lstrip().startswith(b"#EXTM3U") or b"#EXT" in head or len(head) > 0
    except Exception as e:
        s["ok"], s["note"] = False, str(e)[:120]
    return s


def check_radio(s: dict) -> dict:
    try:
        req = urllib.request.Request(s["url"], headers={**UA, "Icy-MetaData": "0"})
        with urllib.request.urlopen(req, timeout=12) as r:
            ctype = r.headers.get("Content-Type", "")
            chunk = r.read(4096)
        s["ok"] = bool(chunk) and ("audio" in ctype or "mpegurl" in ctype or "ogg" in ctype or "octet" in ctype)
        s["note"] = ctype
    except Exception as e:
        s["ok"], s["note"] = False, str(e)[:120]
    return s


def check_podcast(p: dict) -> dict:
    try:
        root = ET.fromstring(get(p["feed"], timeout=20))
        ch = root.find("channel")
        desc = (ch.findtext("description") or "") if ch is not None else ""
        eps = []
        for it in root.iter("item"):
            enc = it.find("enclosure")
            if enc is not None and "audio" in (enc.get("type") or "audio"):
                eps.append({"title": (it.findtext("title") or "").strip(), "url": enc.get("url"),
                            "date": (it.findtext("pubDate") or "")[:16]})
            if len(eps) >= 5:
                break
        p["episodes"], p["ok"] = eps, bool(eps)
        letters = guess_lang(p["title"], desc, *[e["title"] for e in eps])
        p["flag"] = "native-letters" if letters == p["lang"] else ("other-language" if letters else "")
        p["about"] = re.sub(r"<[^>]+>", " ", desc)[:240].strip()
    except Exception as e:
        p["ok"], p["note"] = False, str(e)[:120]
    return p


def keep_podcast(p: dict) -> bool:
    """Feeds in the right language: native letters, or found by a native-language term with no
    other language's letters (Turkish learners' shows are often written in English)."""
    return p.get("ok") and p["flag"] != "other-language" and (p["flag"] == "native-letters" or p["lang"] == "turkish"
                                                             or any(ch in p["term"] for ch in "ҙҫҡғәөүҗңһ"))


def write_m3u(rows: list[dict]):
    """playlists/found_<lang>.m3u: open in VLC, and check_streams.py can test them too."""
    for lang in LANGS:
        mine = [t for t in rows if t["lang"] == lang]
        if mine:
            code = {"tatar": "tt", "bashkir": "ba", "turkish": "tr"}[lang]
            group = f"{lang.title()} TV (iptv-org)"
            body = "#EXTM3U\n" + "".join(f'#EXTINF:-1 tvg-language="{code}" group-title="{group}",{t["name"]}\n{t["url"]}\n'
                                         for t in mine)
            (ROOT / "playlists" / f"found_{lang}.m3u").write_text(body, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args(argv)
    found = {"radio": [], "podcasts": [], "tv": []}
    for lang, cfg in LANGS.items():
        r, p, t = radio(lang, cfg), podcasts(lang, cfg), tv(lang)
        print(f"{lang}: {len(r)} radio stations, {len(p)} podcast feeds, {len(t)} TV streams found")
        found["radio"] += r
        found["podcasts"] += p
        found["tv"] += t
    if not a.no_check:
        with cf.ThreadPoolExecutor(12) as ex:
            found["radio"] = list(ex.map(check_radio, found["radio"]))
            found["podcasts"] = list(ex.map(check_podcast, found["podcasts"]))
            found["tv"] = list(ex.map(check_tv, found["tv"]))
        found["tv"] = [t for t in found["tv"] if t["ok"]]
        found["radio"] = [s for s in found["radio"] if s["ok"]]
        found["podcasts"] = [p for p in found["podcasts"] if keep_podcast(p)]
    found["radio"].sort(key=lambda s: (s["lang"], s["flag"] != "native-letters", -s["votes"], s["name"].lower()))
    found["tv"].sort(key=lambda t: (t["lang"], t["news"], t["name"].lower()))   # peace first: news last
    found["podcasts"].sort(key=lambda p: (p["lang"], p["flag"] != "native-letters", p["title"].lower()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "about": "Radio stations and podcasts in Tatar, Bashkir and Turkish, found by tools/find_media.py "
                 "(radio-browser.info and the Apple Podcasts search, searched in each language's own words) "
                 "and checked from the PC. Played straight from their owners; nothing is copied.",
        "checked": dt.date.today().isoformat(), **found}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for lang in LANGS:
        print(f"  {lang}: {sum(s['lang'] == lang for s in found['radio'])} radio that play, "
              f"{sum(p['lang'] == lang for p in found['podcasts'])} podcasts with episodes, "
              f"{sum(t['lang'] == lang for t in found['tv'])} TV streams that answer")
    write_m3u(found["tv"])
    print(f"wrote {OUT}")


if __name__ == "__main__":
    sys.exit(main())
