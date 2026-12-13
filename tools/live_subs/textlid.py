"""Which language is this line of text: Bashkir, Tatar or Russian?

Two readers, same answer shape ({"ba": p, "tt": p, "ru": p}):

* CueLid: zero-dependency letter and word cues. Always available, easy to
  explain, and the fallback when the ONNX model is not downloaded.
* OnnxLid: failed09/bashkir-lid-multiclass (Apache-2.0, ONNX, ba/tt/ru/other).
  Its own card says Bashkir recall is 81.7% and short Turkic lines stay
  ambiguous, so the judge never trusts it alone.

Cues (each checked against a counterexample in tests/test_live_subs.py):
  ҙ ҫ    only Bashkir writes them            -> ba (strong)
  ҡ ғ    Bashkir letters, but a Bashkir model also writes them for the
         same uvular sounds in Tatar speech  -> ba (weak)
  ч      common in Tatar (ачылды), Bashkir says с (асылды) -> tt (weak)
  җ      only Tatar writes it                -> tt
  ә ө ү ң һ ғ shared by ba and tt             -> Turkic, not ru
  ё ъ щ  common in Russian, rare in ba/tt    -> ru (weak)
  function words: и, в, не, что ... (ru); менән, һин, беҙ (ba);
  белән, син, без (tt). һәм is shared, so it is in neither list.
"""
from __future__ import annotations

import math
import re
import unicodedata

LANGS = ("ba", "tt", "ru")

BA_LETTERS = set("ҙҫ")
BA_WEAK = set("ҡғ")
TT_WEAK = set("ч")
TT_LETTERS = set("җ")
TURKIC_LETTERS = set("әөүңһ")
RU_HINT_LETTERS = set("ёъщ")

RU_WORDS = set("""и в не на что это как по но он она они мы вы я с к у за из
от до же ли бы или так все всё был была было были есть нет да для при о об
его её их мне меня тебя себя очень уже еще ещё когда где который которая
сегодня сейчас время года году россии москве""".split())
BA_WORDS = set("""менән һин һеҙ беҙ был ине түгел ҡалай ниңә һәләм рәхмәт
бөгөн ҡайҙа ҡасан нимә әйҙә ҡыҙ бына шулай уның уларҙың""".split())
TT_WORDS = set("""белән син сез без бу иде түгел ничек нигә сәлам рәхмәт
бүген кайда кайчан нәрсә әйдә кыз менә шулай аның аларның""".split())
# "түгел" and "рәхмәт" are in both on purpose: they cancel out.

WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text or "").lower()


def softmax(scores: dict[str, float]) -> dict[str, float]:
    top = max(scores.values())
    exp = {k: math.exp(v - top) for k, v in scores.items()}
    total = sum(exp.values())
    return {k: v / total for k, v in exp.items()}


class CueLid:
    name = "cues"

    def scores(self, text: str) -> dict[str, float]:
        t = _norm(text)
        s = {k: 0.0 for k in LANGS}
        letters = [c for c in t if c.isalpha()]
        if not letters:
            return s
        for c in letters:
            if c in BA_LETTERS:
                s["ba"] += 2.0
            elif c in TT_LETTERS:
                s["tt"] += 2.0
            elif c in BA_WEAK:
                s["ba"] += 1.0
                s["tt"] += 0.5
            elif c in TT_WEAK:
                s["tt"] += 0.6
            elif c in TURKIC_LETTERS:
                s["ba"] += 0.7
                s["tt"] += 0.7
            elif c in RU_HINT_LETTERS:
                s["ru"] += 0.7
        for w in WORD_RE.findall(t):
            if w in RU_WORDS:
                s["ru"] += 1.5
            if w in BA_WORDS:
                s["ba"] += 1.5
            if w in TT_WORDS:
                s["tt"] += 1.5
        # Plain Cyrillic with no Turkic letter at all leans Russian, a little
        # more for longer lines (a short Turkic word can lack special letters).
        if not any(c in BA_LETTERS | BA_WEAK | TT_LETTERS | TURKIC_LETTERS for c in letters):
            s["ru"] += min(3.0, 0.08 * len(letters))
        return s

    def proba(self, text: str) -> dict[str, float]:
        return softmax(self.scores(text))


class OnnxLid:
    """Wraps failed09/bashkir-lid-multiclass (download once on the laptop)."""

    name = "onnx"

    def __init__(self, model_dir: str):
        import sys

        sys.path.insert(0, model_dir)
        from lid import LanguageIdentifier  # type: ignore  # noqa: E402

        self._lid = LanguageIdentifier(model_dir=model_dir)
        self._classes = [str(c) for c in self._lid.classes.tolist()]

    def proba(self, text: str) -> dict[str, float]:
        row = self._lid.predict_proba([text])[0]
        p = {c: float(v) for c, v in zip(self._classes, row)}
        out = {k: p.get(k, 0.0) for k in LANGS}
        total = sum(out.values()) or 1.0
        return {k: v / total for k, v in out.items()}


class BlendLid:
    """Average of the readers you have (cues always count once)."""

    def __init__(self, readers):
        self.readers = list(readers)
        self.name = "+".join(r.name for r in self.readers)

    def proba(self, text: str) -> dict[str, float]:
        ps = [r.proba(text) for r in self.readers]
        return {k: sum(p[k] for p in ps) / len(ps) for k in LANGS}


def load_lid(onnx_dir: str | None = None):
    readers = [CueLid()]
    if onnx_dir:
        readers.append(OnnxLid(onnx_dir))
    return BlendLid(readers)
