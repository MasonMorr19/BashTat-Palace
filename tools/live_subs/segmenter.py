"""Cut a live 16 kHz mono stream into short speech pieces.

Zero dependencies beyond numpy. Energy-based: a 30 ms frame is "voiced" when
it is 9 dB above a running noise floor (the 10th percentile of the last ~20 s).
A piece ends after `pause` seconds of quiet, or is cut at `max_len` seconds at
the quietest frame of its last 1.5 s, so captions keep flowing through music
and fast talk. Short pieces are what make code-switching workable: every piece
gets its own language decision.

Limits (honest): music and crowd noise also count as "voiced"; the ASR
confidence filter downstream drops most of that junk.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

SR = 16_000
FRAME = 480  # 30 ms


@dataclass
class Piece:
    start: float  # seconds since the stream began
    end: float
    audio: np.ndarray  # float32 mono 16 kHz


class Segmenter:
    def __init__(self, pause=0.45, min_len=0.6, max_len=6.0, margin_db=9.0, pad=0.15):
        self.pause_frames = int(pause * SR / FRAME)
        self.min_frames = int(min_len * SR / FRAME)
        self.max_frames = int(max_len * SR / FRAME)
        self.pad_frames = int(pad * SR / FRAME)
        self.margin_db = margin_db
        self._rest = np.zeros(0, np.float32)
        self._frames: list[np.ndarray] = []
        self._levels: list[float] = []
        self._history = deque(maxlen=int(20 * SR / FRAME))
        self._pre = deque(maxlen=self.pad_frames)
        self._quiet = 0
        self._t = 0  # frames seen
        self._start = 0

    @staticmethod
    def level_db(frame: np.ndarray) -> float:
        rms = float(np.sqrt(np.mean(frame.astype(np.float64) ** 2)) + 1e-9)
        return 20.0 * np.log10(rms)

    def floor_db(self) -> float:
        if len(self._history) < 10:
            return -60.0
        return float(np.percentile(np.fromiter(self._history, float), 10))

    def feed(self, samples: np.ndarray):
        """Feed any number of samples; yields finished Pieces."""
        data = np.concatenate([self._rest, np.asarray(samples, np.float32).ravel()])
        n = len(data) // FRAME
        self._rest = data[n * FRAME:]
        for i in range(n):
            yield from self._frame(data[i * FRAME:(i + 1) * FRAME])

    def flush(self):
        if self._frames:
            yield from self._emit(len(self._frames), carry=False)

    def _frame(self, frame: np.ndarray):
        lvl = self.level_db(frame)
        voiced = lvl > max(self.floor_db() + self.margin_db, -50.0)
        self._history.append(lvl)
        self._t += 1
        if not self._frames:
            if voiced:
                self._start = self._t - 1 - len(self._pre)
                self._frames = list(self._pre) + [frame]
                self._levels = [-99.0] * len(self._pre) + [lvl]
                self._quiet = 0
            else:
                self._pre.append(frame)
            return
        self._frames.append(frame)
        self._levels.append(lvl)
        self._quiet = 0 if voiced else self._quiet + 1
        if self._quiet >= self.pause_frames:
            keep = len(self._frames) - self._quiet + self.pad_frames
            yield from self._emit(min(keep, len(self._frames)), carry=False)
        elif len(self._frames) >= self.max_frames:
            look = min(len(self._frames) - 1, int(1.5 * SR / FRAME))
            tail = self._levels[-look:]
            cut = len(self._frames) - look + int(np.argmin(tail)) + 1
            yield from self._emit(cut, carry=True)

    def _emit(self, k: int, carry: bool):
        frames, levels = self._frames[:k], self._levels[:k]
        rest_f, rest_l = self._frames[k:], self._levels[k:]
        start = self._start
        self._frames, self._levels, self._quiet = [], [], 0
        self._pre.clear()
        if carry and rest_f:  # cut in mid-speech: the rest starts the next piece
            self._frames, self._levels = rest_f, rest_l
            self._start = start + k
        if len(frames) - levels.count(-99.0) >= self.min_frames:
            audio = np.concatenate(frames)
            yield Piece(start * FRAME / SR, (start + len(frames)) * FRAME / SR, audio)
