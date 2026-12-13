#!/usr/bin/env python3
"""Which streams in playlists/*.m3u actually play from here? (run on the laptop)

For each stream it tries to open the link and decode about one second of
sound with PyAV (no picture, no window), with a 30 s timeout (some VGTRK
streams take 10 s just to open). The result goes to
playlists/stream_status.json ({url: {ok, checked, note}}); then
tools/build_channels.py puts it on the channel cards.

    python tools/check_streams.py                 # every playlist
    python tools/check_streams.py --only cyprus   # playlists whose name has "cyprus"

A stream that fails here may still play in VLC (VLC sends other headers, and
some need a VPN in their country), so a failure is "did not play from this
laptop on this date", not "dead".
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import socket
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_channels import PLAYLISTS, STATUS, parse  # noqa: E402


def tidy(msg: str) -> str:
    """'[Errno 858797304] Server returned 403 Forbidden (access denied): url' -> '403 Forbidden'."""
    msg = re.sub(r"^\[Errno -?\d+\]\s*", "", msg.split(": http")[0].split(": '")[0])
    msg = re.sub(r"^Server returned\s*", "", msg).replace(" (access denied)", "")
    msg = re.sub(r"Error number (-?\d+) occurred", r"error \1", msg)
    msg = msg.replace("Server Error reply", "server error").replace("5XX server error", "5XX server error")
    if "Immediate exit requested" in msg:
        return "timeout (Immediate exit requested)"
    if "10054" in msg:
        return "connection reset"
    return msg.strip()[:80]


def probe(url: str, timeout: float = 30.0) -> tuple[bool, str]:
    host = urlparse(url).hostname or ""
    try:
        socket.getaddrinfo(host, None)
    except OSError:
        return False, "host name not found (DNS)"
    try:
        import av  # noqa: PLC0415

        with av.open(url, timeout=timeout) as c:
            if not c.streams.audio:
                return False, "no sound track"
            got = 0.0
            for frame in c.decode(c.streams.audio[0]):
                got += frame.samples / (frame.sample_rate or 1)
                if got >= 1.0:
                    return True, ""
            return False, "ended before 1 s of sound"
    except Exception as e:  # noqa: BLE001
        return False, tidy(str(e)) or type(e).__name__


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cards = [c for f in sorted(PLAYLISTS.glob("*.m3u")) if a.only in f.stem for c in parse(f) if c["stream"]]
    status = json.loads(STATUS.read_text(encoding="utf-8")) if STATUS.exists() else {}
    today = dt.date.today().isoformat()
    with cf.ThreadPoolExecutor(a.workers) as pool:
        for c, (ok, note) in zip(cards, pool.map(lambda c: probe(c["stream"]), cards)):
            status[c["stream"]] = {"ok": ok, "checked": today, "note": note}
            print(f"{'OK  ' if ok else 'FAIL'} {c['group']:<18} {c['name']:<32} {note}")
    STATUS.write_text(json.dumps(dict(sorted(status.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    good = sum(status[c["stream"]]["ok"] for c in cards)
    print(f"\n{good} of {len(cards)} play from here. Saved {STATUS.relative_to(ROOT)}; "
          "now run python tools/build_channels.py")


if __name__ == "__main__":
    main()
