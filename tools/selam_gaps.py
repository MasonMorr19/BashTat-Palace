"""Gap drills for the 📗 Сәлам course room, shared by app.py and the explorer: gap() hides one word of a sentence."""
from __future__ import annotations

import re

def gap(sentence: str) -> tuple[str, str]:
    """('Без ... җыябыз.', 'җиләк'): the longest word is hidden; of equals, the last one."""
    words = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", sentence)
    word = max(reversed(words), key=len)
    i = sentence.rindex(word)
    return sentence[:i] + "_____" + sentence[i + len(word):], word.lower()
