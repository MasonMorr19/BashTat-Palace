#!/usr/bin/env python3
"""A printable study PDF of four palaces, where every word can be heard.

    python tools/build_pdf.py              # writes BashTat-study.pdf here (git-ignored)
    python tools/build_pdf.py out.pdf

Each word card shows the word large, its beats, the meaning and the note,
with a "▶ listen" link and a small QR code. Tap the link on a screen, or point
a phone camera at the QR on paper: both open that word's recorded clip, which
plays in the browser (raw.githubusercontent.com serves it as audio/mpeg).
So the sound needs the internet, but no app. Clips can't live inside the PDF
itself: embedded sound plays only in Adobe Acrobat, not in phone or browser
viewers.

Walk order: palace › wing › station, as in the app. Font: DejaVu Sans
(tools/fonts, free licence) because it has every Bashkir and Tatar letter
(ә ө ү ң һ ҙ ҫ ҡ ғ җ).
Needs: pip install reportlab
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "tools" / "fonts"
NAMES = {"bashkir": "Bashkort Mind · Башҡорт", "tatar": "Tatar Mind · Татар", "turkish": "Turkish Mind · Gül", "russian": "Russian Mind · Русский"}
ACCENT = {"bashkir": "#1f6f5c", "tatar": "#8a3b12", "turkish": "#a3203a", "russian": "#28568a"}


def data() -> dict:
    s = (ROOT / "explorer" / "data.js").read_text(encoding="utf-8")
    return json.loads(s.split("=", 1)[1].strip().rstrip(";"))


def clip_url(d: dict, p: dict, clip: str) -> str:
    return f'{d["raw"]}{p["clipBase"]}{clip}.mp3'


def build(out) -> dict:
    from reportlab.graphics import renderPDF  # noqa: PLC0415
    from reportlab.graphics.barcode.qr import QrCodeWidget  # noqa: PLC0415
    from reportlab.graphics.shapes import Drawing  # noqa: PLC0415
    from reportlab.lib import colors  # noqa: PLC0415
    from reportlab.lib.pagesizes import A4  # noqa: PLC0415
    from reportlab.lib.units import mm  # noqa: PLC0415
    from reportlab.pdfbase import pdfmetrics  # noqa: PLC0415
    from reportlab.pdfbase.ttfonts import TTFont  # noqa: PLC0415
    from reportlab.pdfgen import canvas  # noqa: PLC0415

    pdfmetrics.registerFont(TTFont("DV", str(FONTS / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DVB", str(FONTS / "DejaVuSans-Bold.ttf")))
    from reportlab.pdfbase.ttfonts import TTFontFile  # noqa: PLC0415

    have = set(TTFontFile(str(FONTS / "DejaVuSans.ttf")).charToGlyph)

    def ok(text):
        """Drop characters the font can't draw (mostly emoji), so no empty boxes print."""
        return " ".join("".join(ch for ch in str(text) if ord(ch) in have or ch == " ").split())

    d = data()
    W, H = A4
    M = 16 * mm
    c = canvas.Canvas(out, pagesize=A4, invariant=1)  # invariant: same input, same bytes
    c.setTitle("BashTat study book")
    c.setAuthor("BashTat Palace")
    stats = {"pages": 0, "words": 0, "with_audio": 0}
    y = [H - M]
    page_no = [1]

    def footer():
        c.setFont("DV", 9)
        c.setFillColor(colors.HexColor("#5b616b"))
        c.drawCentredString(W / 2, 9 * mm, f"BashTat · {page_no[0]}")

    def new_page():
        footer()
        c.showPage()
        page_no[0] += 1
        y[0] = H - M

    def need(h):
        if y[0] - h < 16 * mm:
            new_page()

    def wrap(text, font, size, width):
        words, lines, cur = str(text).split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if pdfmetrics.stringWidth(t, font, size) <= width:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        return lines + ([cur] if cur else [])

    # Title page
    c.setFont("DVB", 34)
    c.drawString(M, H - 60 * mm, "БашТат · BashTat")
    c.setFont("DV", 16)
    c.drawString(M, H - 72 * mm, "Study book: the four palaces, word by word, in walk order")
    c.setFont("DV", 12)
    for i, line in enumerate([
        "How to hear a word: tap ▶ listen on a screen, or point a phone camera at its QR code",
        "on paper. The clip opens and plays in the browser (needs the internet, no app).",
        "Beats split hard words into spoken chunks: say each beat, then the whole word.",
        "Made from the BashTat Palace repository by tools/build_pdf.py.",
    ]):
        c.drawString(M, H - 90 * mm - i * 7 * mm, line)
    new_page()

    for p in d["palaces"]:
        accent = colors.HexColor(ACCENT[p["id"]])
        need(30 * mm)
        c.setFillColor(accent)
        c.setFont("DVB", 24)
        c.drawString(M, y[0] - 10 * mm, NAMES.get(p["id"], p["name"]))
        y[0] -= 18 * mm
        for w in p["wings"]:
            for s in w["stations"]:
                words = [x for x in s["words"] if x.get("en")]
                if not words:
                    continue
                need(26 * mm)
                c.setFillColor(colors.black)
                c.setFont("DVB", 14)
                c.drawString(M, y[0] - 6 * mm, ok(w["name"]))
                c.setFont("DV", 11)
                c.setFillColor(colors.HexColor("#5b616b"))
                c.drawString(M, y[0] - 12 * mm, ok(s["title"]))
                y[0] -= 17 * mm
                for x in words:
                    note = wrap(ok(x.get("note", "")), "DV", 9.5, W - 2 * M - 34 * mm)[:3]
                    h = (24 + 4.2 * len(note)) * mm
                    need(h)
                    top = y[0]
                    c.setStrokeColor(colors.HexColor("#d9dce1"))
                    c.line(M, top, W - M, top)
                    c.setFillColor(colors.black)
                    c.setFont("DVB", 22)
                    c.drawString(M, top - 9 * mm, ok(x["w"]))
                    tx = M
                    c.setFont("DV", 12.5)
                    line2 = " · ".join(v for v in [x.get("beats") if x.get("beats") != x["w"] else "", x["en"]] if v)
                    c.setFillColor(accent)
                    c.drawString(tx, top - 16 * mm, ok(line2)[:90])
                    c.setFillColor(colors.HexColor("#5b616b"))
                    c.setFont("DV", 9.5)
                    for i, ln in enumerate(note):
                        c.drawString(tx, top - (21 + 4.2 * i) * mm, ln)
                    stats["words"] += 1
                    if x.get("clip") and (ROOT / p["clipBase"] / f'{x["clip"]}.mp3').is_file():
                        url = clip_url(d, p, x["clip"])
                        q = QrCodeWidget(url, barLevel="L")
                        b = q.getBounds()
                        size = 20 * mm
                        dr = Drawing(size, size, transform=[size / (b[2] - b[0]), 0, 0, size / (b[3] - b[1]), 0, 0])
                        dr.add(q)
                        renderPDF.draw(dr, c, W - M - size, top - size - 2 * mm)
                        c.setFillColor(accent)
                        c.setFont("DV", 10)
                        lx = W - M - size - 24 * mm
                        c.drawString(lx, top - 9 * mm, "▶ listen")
                        c.linkURL(url, (lx, top - 11 * mm, lx + 20 * mm, top - 5 * mm), relative=0)
                        c.linkURL(url, (W - M - size, top - size - 2 * mm, W - M, top - 2 * mm), relative=0)
                        stats["with_audio"] += 1
                    y[0] = top - h
        new_page()
    c.save()
    stats["pages"] = page_no[0] - 1
    return stats


def pdf_bytes() -> bytes:
    buf = io.BytesIO()
    build(buf)
    return buf.getvalue()


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "BashTat-study.pdf")
    r = build(out)
    print(f"wrote {out}: {r['pages']} pages, {r['words']} words, {r['with_audio']} with a listen link")
