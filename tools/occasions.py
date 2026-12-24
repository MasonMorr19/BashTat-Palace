"""Sort example sentences into occasions (greetings, food, travel...) by words in their English line.

One list, used by both apps: build_explorer.py stores each palace's matches as sentence numbers
(D.open[palace].occasions) and Streamlit's 💬 Example Sentences room calls match() itself.
A sentence can sit in more than one occasion. It is a word match, not a reading of the sentence,
so a few land in an odd group; add or remove words below to steer it.

    python tools/occasions.py      # how many sentences each palace has per occasion
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# id, label, English words, separated by commas. A word also matches with a plain ending ("eat"
# finds eats, eating; not "cathedral" for "cat"); a trailing * matches any ending. "ask" takes every line ending in "?".
OCCASIONS = [
    ("greet", "👋 Greetings and polite words", "hello, hi, good morning, good evening, good night, goodbye, bye, thank, please, sorry, excuse me, welcome, nice to meet, how are you, congratulat*"),
    ("family", "👪 Family and home", "mother, father, mom, dad, mum, parent, son, daughter, brother, sister, grandmother, grandfather, grandma, grandpa, wife, husband, family, child, baby, uncle, aunt, cousin, home, house, kitchen, room"),
    ("food", "🍲 Food and drink", "eat, ate, food, drink, tea, coffee, bread, milk, water, soup, meat, fish, apple, fruit, vegetable, dinner, lunch, breakfast, cook, hungry, thirsty, restaurant, cafe, delicious, honey, sugar"),
    ("shop", "🛒 Shopping and money", "buy, bought, sell, sold, shop, store, market, price, cost, expensive, cheap, money, pay, paid, ruble, lira, dollar"),
    ("travel", "🚆 Travel and directions", "train, bus, car, taxi, plane, airport, station, ticket, road, street, travel, trip, journey, city, village, map, turn left, turn right, where is, hotel, bridge"),
    ("time", "⏰ Time and dates", "today, tomorrow, yesterday, morning, evening, night, week, month, year, hour, minute, o'clock, early, late, monday, tuesday, wednesday, thursday, friday, saturday, sunday"),
    ("weather", "🌦️ Weather and seasons", "weather, rain, snow, sun, wind, cold, hot, warm, winter, summer, spring, autumn, cloud, storm"),
    ("health", "🩺 Health and the body", "doctor, hospital, sick, ill, pain, hurt, medicine, head, heart, hand, eye, tooth, teeth, body, tired, sleep"),
    ("work", "💼 Work and school", "work, job, office, boss, school, teacher, student, lesson, class, study, learn, university, exam, homework, book"),
    ("feel", "💛 Feelings", "love, happy, sad, angry, afraid, fear, glad, hope, miss, worry, laugh, cry, smile, lonely, proud"),
    ("feast", "🎉 Holidays and celebrations", "holiday, birthday, wedding, festival, celebrat*, party, gift, present, new year, guest, dance, song, sing, music"),
    ("nature", "🌲 Nature and animals", "tree, forest, river, lake, mountain, sea, field, flower, bird, horse, dog, cat, cow, sheep, bee, wolf, bear, animal, garden"),
    ("faith", "🕊️ Faith and peace", "peace, pray, god, church, mosque, faith, soul, bless, forgive"),
    ("ask", "❓ Asking questions", ""),
]


def _pattern(words):
    alts = sorted((w.strip() for w in words.split(",") if w.strip()), key=len, reverse=True)
    def one(w):
        return re.escape(w[:-1]) + r"\w*" if w.endswith("*") else re.escape(w) + r"(?:s|es|ed|d|ing|er|ers|'s)?\b"
    return re.compile(r"\b(?:" + "|".join(one(w) for w in alts) + ")", re.I) if alts else None


_RULES = [(oid, _pattern(words)) for oid, _label, words in OCCASIONS]


def match(en):
    """Occasion ids for one English line."""
    en = (en or "").strip()
    return [oid for oid, pat in _RULES if (pat.search(en) if pat else en.endswith("?"))]


def labels():
    return [(oid, label) for oid, label, _ in OCCASIONS]


def index(sentences, en_of=lambda s: s[1]):
    """{occasion id: [sentence numbers]} for a list of sentences."""
    out = {oid: [] for oid, _ in labels()}
    for i, s in enumerate(sentences):
        for oid in match(en_of(s)):
            out[oid].append(i)
    return {k: v for k, v in out.items() if v}


if __name__ == "__main__":
    for pid in ("bashkir", "tatar", "turkish", "russian"):
        f = ROOT / "app" / "data" / pid / "examples.json"
        if not f.is_file():
            continue
        sents = json.loads(f.read_text(encoding="utf-8")).get("sentences", [])
        ix = index(sents, lambda s: s.get("en", ""))
        print(pid, len(sents), {k: len(v) for k, v in ix.items()})
