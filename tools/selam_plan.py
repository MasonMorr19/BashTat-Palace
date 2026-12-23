"""Pace and gap drills for the 📗 Сәлам course room, shared by app.py and the explorer.

The course is taught at a steady 10 to 15 weeks; the owner's accelerated class took 7. weeks() deals the
lessons of a stretch of modules out in order, as evenly as they go. gap() hides one word of a sentence.
"""
from __future__ import annotations

import re

PACES = [(7, "7 weeks · accelerated"), (10, "10 weeks · steady"), (12, "12 weeks · steady"), (15, "15 weeks · gentle")]
RHYTHM = [("Day 1", "🃏 Words and the grammar note of each lesson"), ("Day 2", "🗣️ Sentence quiz: read and understand"),
          ("Day 3", "🎧 Listen: the same sentences by ear"), ("Day 4", "✏️ Fill the gap, then write two sentences of your own"),
          ("Day 5", "💬 What do you say?, then the meaning quiz as a review")]


def gap(sentence: str) -> tuple[str, str]:
    """('Без ... җыябыз.', 'җиләк'): the longest word is hidden; of equals, the last one."""
    words = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", sentence)
    word = max(reversed(words), key=len)
    i = sentence.rindex(word)
    return sentence[:i] + "_____" + sentence[i + len(word):], word.lower()


def weeks(modules: list, n: int) -> list[list[tuple[int, int]]]:
    """n lists of (module index, lesson index), in course order, sizes differing by at most one."""
    flat = [(m, i) for m, mod in enumerate(modules) for i in range(len(mod["lessons"]))]
    return [flat[len(flat) * w // n: len(flat) * (w + 1) // n] for w in range(n)]
