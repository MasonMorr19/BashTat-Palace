"""Check the selected headwords against local split PDFs. Do not copy book text."""
import argparse
from pathlib import Path
import re

from nature_walk import load, comparisons

# The 2005 PDF uses Cyrillic codepoints from a legacy font, plus two stress marks.
FONT = str.maketrans("ѓєїљњћќўџЃЄЇЉЊЋЌЎЏ", "ғәөҡңһҫүҙҒӘӨҠҢҺҪҮҘ", "†јЈ")


def normalize(text):
    return text.translate(FONT).replace("-\n", "")


def check(directory):
    import pymupdf
    words = [w for w in load()[0].values() if w.get("page")] + comparisons()
    missing = []
    for start, end in [(1, 200), (201, 400), (401, 600), (601, 808)]:
        filename = directory / f"Rus-Bash Dictionary pg {start}-{end}.pdf"
        with pymupdf.open(filename) as book:
            if len(book) != end - start + 1:
                raise ValueError(f"Check the page range of {filename.name}")
            for entry in words:
                page = int(entry["page"])
                if not start <= page <= end:
                    continue
                text = normalize(book[page - start].get_text())
                head = re.escape(entry["russian"].upper())
                target = re.escape(entry["bashkir"])
                # Allow numbered senses but never match the next dictionary line's headword.
                hits = re.finditer(rf"^{head}\b", text, re.M)
                if not any(re.search(rf"\b{target}\b", re.split(r"\n[А-ЯЁ]{2,}\b", text[m.end():m.end()+200])[0])
                           for m in hits):
                    missing.append(f"{entry['russian']} (p. {page})")
    if missing:
        raise SystemExit("Inspect these entries in the local volumes: " + ", ".join(missing))
    print(f"{len(words)} Russian–Bashkir pairs found on their cited pages. Verify senses separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    check(parser.parse_args().directory)
