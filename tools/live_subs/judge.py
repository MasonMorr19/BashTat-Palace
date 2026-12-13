"""Decide, piece by piece, whether a stretch of speech is Bashkir, Tatar or Russian.

Example first: a news anchor says "Бөгөн Өфөлә ... " then switches to
"В Уфе открыли новый корпус". The segmenter cuts at the pause; each piece is
heard by BOTH the Russian and the Bashkir engine. For each language L:

    score(L) = conf(L)                 how sure L's own engine was (mean log-prob)
             + w_lid * log p(L | text) does the text it wrote read like L?
             + prior(L)                e.g. a Bashkir channel leans ba
             + stick  if L was the last piece's language (people don't
                      switch every second; this damps flicker)

The highest score wins. If the winner beats the runner-up by less than
`unsure_margin`, the caption is marked "?" so you know to take it lightly.
Tatar has no engine by default: its score reuses the Bashkir engine's text
and confidence, and a Tatar caption is then marked "≈" (Bashkir spelling).
Pieces whose best engine was guessing (conf < min_conf) are dropped: that is
usually music, jingles or crowd noise.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

LANGS = ("ba", "tt", "ru")


@dataclass
class Caption:
    start: float
    end: float
    lang: str
    text: str
    conf: float
    sure: bool = True
    approx: bool = False  # Tatar shown with the Bashkir engine's spelling
    scores: dict = field(default_factory=dict)

    @property
    def mark(self) -> str:
        return ("≈" if self.approx else "") + ("" if self.sure else "?")


class Judge:
    def __init__(self, engines: dict, lid, prior: dict | None = None, stick: float = 0.4,
                 w_lid: float = 0.6, min_conf: float = -1.0, unsure_margin: float = 0.35):
        self.engines, self.lid = engines, lid
        self.prior = {k: 0.0 for k in LANGS} | (prior or {})
        self.stick, self.w_lid = stick, w_lid
        self.min_conf, self.unsure_margin = min_conf, unsure_margin
        self.last: str | None = None

    def decide(self, piece) -> Caption | None:
        heard = {lang: eng.hear(piece.audio) for lang, eng in self.engines.items() if lang in LANGS}
        if "tt" not in heard and "ba" in heard:
            source = {"tt": "ba"}
        else:
            source = {}
        scores, texts, confs = {}, {}, {}
        for lang in LANGS:
            h = heard.get(source.get(lang, lang))
            if h is None or not h.text.strip():
                continue
            p = self.lid.proba(h.text).get(lang, 0.0)
            s = h.conf + self.w_lid * math.log(p + 1e-3) + self.prior.get(lang, 0.0)
            if lang == self.last:
                s += self.stick
            scores[lang], texts[lang], confs[lang] = s, h.text.strip(), h.conf
        if not scores:
            return None
        ranked = sorted(scores, key=scores.get, reverse=True)
        win = ranked[0]
        if confs[win] < self.min_conf:
            return None
        margin = scores[win] - scores[ranked[1]] if len(ranked) > 1 else 9.0
        self.last = win
        return Caption(piece.start, piece.end, win, texts[win], confs[win],
                       sure=margin >= self.unsure_margin, approx=win in source,
                       scores={k: round(v, 3) for k, v in scores.items()})


class SingleJudge:
    """One language, one engine (Tagalog or Turkish via Whisper): no choosing, only dropping guesses."""

    def __init__(self, engine, lang: str, min_conf: float = -1.0):
        self.engine, self.lang, self.min_conf = engine, lang, min_conf

    def decide(self, piece) -> Caption | None:
        h = self.engine.hear(piece.audio)
        if not h.text.strip() or h.conf < self.min_conf:
            return None
        return Caption(piece.start, piece.end, self.lang, h.text.strip(), h.conf)
