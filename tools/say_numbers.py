"""Spell numbers out before a voice reads them (Tatar, Bashkir, Turkish).

The offline MMS voices have almost no digits in their alphabet, so "1453 елда, 21 яшендә" was read as
"1 елда 1 яшендә". say_numbers() turns every digit into words in the clip's own language:

    21 яшендә -> егерме бер яшендә        1453 елда -> мең дүрт йөз илле өченче елда (a year is an ordinal)
    16-нчы    -> уналтынчы                10нан -> уннан        3 октябрь -> өченче октябрь
    12,8 км   -> унике бөтен уннан сигез километр               8:30 -> сигез утыз

    python tools/say_numbers.py tat "Ул 1886 елда туган."
Used by make_audio_tat.py, make_audio_tr.py and rerecord_bak.py; tests in tests/test_say_numbers.py.
"""
from __future__ import annotations

import re
import sys

L = {
    "tat": dict(
        ones="ноль бер ике өч дүрт биш алты җиде сигез тугыз".split(),
        tens=" ун егерме утыз кырык илле алтмыш җитмеш сиксән туксан".split(" "),
        big=("йөз", "мең", "миллион", "миллиард"), join="",          # 11 = унбер, one word
        ords={"бер": "беренче", "ике": "икенче", "өч": "өченче", "дүрт": "дүртенче", "биш": "бишенче",
              "алты": "алтынчы", "җиде": "җиденче", "сигез": "сигезенче", "тугыз": "тугызынчы", "ун": "унынчы",
              "егерме": "егерменче", "утыз": "утызынчы", "кырык": "кырыгынчы", "илле": "илленче",
              "алтмыш": "алтмышынчы", "җитмеш": "җитмешенче", "сиксән": "сиксәненче", "туксан": "туксанынчы",
              "йөз": "йөзенче", "мең": "меңенче", "миллион": "миллионынчы", "миллиард": "миллиардынчы",
              "ноль": "нуленче"},
        ord_suffix=r"(?:е|ы)?нч[ыеә]", whole="бөтен", tenth=("уннан", "йөздән", "меңнән"),
        frac={"½": "икедән бер", "¼": "дүрттән бер", "¾": "дүрттән өч"},
        hour="сәгатенә", second="секундына"),
    "bak": dict(
        ones="ноль бер ике өс дүрт биш алты ете һигеҙ туғыҙ".split(),
        tens=" ун егерме утыҙ ҡырҡ илле алтмыш етмеш һикһән туҡһан".split(" "),
        big=("йөҙ", "мең", "миллион", "миллиард"), join=" ",         # 11 = ун бер, two words
        ords={"бер": "беренсе", "ике": "икенсе", "өс": "өсөнсө", "дүрт": "дүртенсе", "биш": "бишенсе",
              "алты": "алтынсы", "ете": "етенсе", "һигеҙ": "һигеҙенсе", "туғыҙ": "туғыҙынсы", "ун": "унынсы",
              "егерме": "егерменсе", "утыҙ": "утыҙынсы", "ҡырҡ": "ҡырҡынсы", "илле": "илленсе",
              "алтмыш": "алтмышынсы", "етмеш": "етмешенсе", "һикһән": "һикһәненсе", "туҡһан": "туҡһанынсы",
              "йөҙ": "йөҙөнсө", "мең": "меңенсе", "миллион": "миллионынсы", "миллиард": "миллиардынсы",
              "ноль": "нуленсе"},
        ord_suffix=r"(?:е|ы|ө|о)?(?:нс|с)[ыеөо]", whole="бөтөн", tenth=("ундан", "йөҙҙән", "меңдән"),
        frac={"½": "икенән бер", "¼": "дүрттән бер", "¾": "дүрттән өс"},
        hour="сәғәтенә", second="секундына"),
    "tur": dict(
        ones="sıfır bir iki üç dört beş altı yedi sekiz dokuz".split(),
        tens=" on yirmi otuz kırk elli altmış yetmiş seksen doksan".split(" "),
        big=("yüz", "bin", "milyon", "milyar"), join=" ",
        ords={"bir": "birinci", "iki": "ikinci", "üç": "üçüncü", "dört": "dördüncü", "beş": "beşinci",
              "altı": "altıncı", "yedi": "yedinci", "sekiz": "sekizinci", "dokuz": "dokuzuncu", "on": "onuncu",
              "yirmi": "yirminci", "otuz": "otuzuncu", "kırk": "kırkıncı", "elli": "ellinci",
              "altmış": "altmışıncı", "yetmiş": "yetmişinci", "seksen": "sekseninci", "doksan": "doksanıncı",
              "yüz": "yüzüncü", "bin": "bininci", "milyon": "milyonuncu", "milyar": "milyarıncı",
              "sıfır": "sıfırıncı"},
        frac={"½": "yarım", "¼": "çeyrek", "¾": "dörtte üç"}),
}
MONTH = (r"(?:гыйнвар|январ|ғинуар|өинуар|феврал|март|апрел|май(?!дан|ҙан)|июн|июл|авгус|сентябр|октябр|ноябр|декабр)\w*")
AGE = r"(?:гасыр|быуат)\w*"
YEAR = r"(?:(?:фискаль|финанс|ҡышҡы|кышкы)\s)?(?:ел|йыл)(?!лык|лыҡ|ъя)\w*"
UNIT = {"км": "километр", "м": "метр", "см": "сантиметр", "мм": "миллиметр", "кг": "килограмм"}
CASE = r"(?:[дтн][аә]н|ҙ[аә]н|[гкғҡ][аә]|[дтҙ][аә]|енең|ын|ы)"     # endings the sources write after a space: "8 дән"


def cardinal(n: int, lang: str) -> str:
    d = L[lang]
    if n == 0:
        return d["ones"][0]
    hundred, thousand, million, milliard = d["big"]
    out = []
    for size, name in ((10**9, milliard), (10**6, million), (1000, thousand)):
        k, n = divmod(n, size)
        if k:
            out += [name] if size == 1000 and k == 1 else [cardinal(k, lang), name]
    k, n = divmod(n, 100)
    if k:
        out += [hundred] if k == 1 else [d["ones"][k], hundred]
    t, o = divmod(n, 10)
    if t == 1 and o:
        out.append(d["tens"][1] + d["join"] + d["ones"][o])
    else:
        out += [d["tens"][t]] * bool(t) + [d["ones"][o]] * bool(o)
    return " ".join(out)


def ordinal(n: int, lang: str) -> str:
    words = cardinal(n, lang)
    for w in sorted(L[lang]["ords"], key=len, reverse=True):
        if words.endswith(w):
            return words[: -len(w)] + L[lang]["ords"][w]
    raise ValueError(f"no ordinal for {n} in {lang}")


def tatar_case(word: str, end: str) -> str:
    """The ending that fits the spoken number, whatever the digits were typed with: 5 + гә -> бишкә."""
    kind = "abl" if end[-1] == "н" and len(end) == 3 else "dat" if end[0] in "гк" else "loc" if len(end) == 2 and end[0] in "дт" else ""
    if not kind:
        return word + end
    back = [c for c in word if c in "аоуыәөүеиэ"][-1] in "аоуы"
    hard = word[-1] in "пфкткшсчщцхһ"
    first = {"abl": "н" if word[-1] in "мнң" else "т" if hard else "д", "dat": "к" if hard else "г", "loc": "т" if hard else "д"}[kind]
    return word + first + ("а" if back else "ә") + ("н" if kind == "abl" else "")


def _turkic(t: str, lang: str) -> str:
    d = L[lang]
    c, o = (lambda s: cardinal(int(s), lang)), (lambda s: ordinal(int(s), lang))

    def glue(word, end):
        return tatar_case(word, end) if lang == "tat" and re.fullmatch(CASE, end) else word + end
    t = re.sub(r"(км|мм|см|м)(?:2|²)(?!\d)", lambda m: "квадрат " + UNIT[m[1]], t)
    t = re.sub(r"(?<![\d.,])\d{1,3}(?: \d{3})+(?!\d)", lambda m: m[0].replace(" ", ""), t)      # 17 000
    t = re.sub(r"(?<![\d.,])(\d{1,3}),(\d{3})(?![\d,])", r"\1\2", t)                             # 17,500
    t = re.sub(r"\$(\d[\d.,]*(?: (?:мең|миллион|миллиард))?)", r"\1 доллар", t)
    t = re.sub(r"№\s*", "номер ", t)
    # speed: "83 км/сәг" is said "сәгатенә 83 километр"
    num = r"\d[\d.,]*(?:\s?[-–]\s?\d[\d.,]*)?"
    t = re.sub(rf"({num}) (\w+)/с[әе][гғ]\b\.?", lambda m: f"{d['hour']} {m[1]} {m[2]}", t)
    t = re.sub(rf"({num}) м/с\b\.?", lambda m: f"{d['second']} {m[1]} метр", t)
    t = re.sub(r"(\d)\s?%(?:[-\s]?(ын|ы)\b)?", lambda m: f"{m[1]} процент{m[2] or ''}", t)
    t = re.sub(r"(\d)[\s-]?(км|мм|см|кг|м)(?:-(?=\w))?(?=(?:г[аә]|ғ[аә]|лы)?(?!\w))", lambda m: f"{m[1]} {UNIT[m[2]]}", t)
    t = re.sub(r"(\d+)\s?([½¼¾])", lambda m: f"{c(m[1])} {d['whole']} {d['frac'][m[2]]}", t)
    t = re.sub(r"[½¼¾]", lambda m: d["frac"][m[0]], t)
    t = re.sub(r"(?<!\d)(\d+)/(\d+)(?!\d)", lambda m: f"{c(m[2])}{'тән' if m[2] == '5' else 'дән'} {c(m[1])}", t)

    def clock(m):
        a, b, end = m[1], m[2], m[3] or ""
        tail = "" if b == "00" else " " + ("ноль " if len(b) == 2 and b[0] == "0" else "") + c(b)
        return glue(c(a) + tail, end)
    glued = rf"(?:[-\s]?({CASE})\b)?"
    t = re.sub(rf"(?<!\d)(\d{{1,2}}):(\d{{1,2}})(?!\d){glued}", clock, t)
    t = re.sub(rf"(?<!\d)(\d{{1,2}})\.(00){glued}", clock, t)
    t = re.sub(rf"(\d+)\.(\d+)(?=-{d['ord_suffix']}|\sрәс)-?", r"\1 \2-", t)                      # figure 1.1
    t = re.sub(r"-(?= рәс)", "", t)
    t = re.sub(r"(\d+)[.,](\d{1,3})(?!\d)", lambda m: f"{c(m[1])} {d['whole']} {d['tenth'][len(m[2]) - 1]} {c(m[2])}", t)
    # ordinals: written endings, dates, centuries, years
    t = re.sub(rf"(\d+)[-\s]?{d['ord_suffix']}(?=\w*)", lambda m: o(m[1]), t) if lang == "tat" else \
        re.sub(rf"(\d+)-?{d['ord_suffix']}(?!\w)", lambda m: o(m[1]), t)
    t = re.sub(rf"(\d+)(\s?[-–]\s?)(\d+)(?= (?:{AGE}|{YEAR}))", lambda m: f"{o(m[1])} {m[3]}"
               if re.match(AGE, t[m.end() + 1:]) or int(m[3]) >= 300 else m[0], t)
    t = re.sub(rf"(\d+)(?= (?:{AGE}|{MONTH}))", lambda m: o(m[1]), t)
    t = re.sub(rf"(\d+)(?= {YEAR})", lambda m: o(m[1]) if 300 <= int(m[1]) <= 2100 and int(m[1]) != 1000 else m[0], t)
    t = re.sub(r"(?<=бр )(\d{4})(?!\d)|(?<=брь )(\d{4})(?!\d)", lambda m: o(m[1] or m[2]), t)     # 11 декабрь 2010
    # case endings: 10нан, 200-гә, 8 дән -> one word with the number
    t = re.sub(rf"(\d+)(?:-(?=[^\W\d])|\s(?={CASE}\b))", r"\1", t)
    return re.sub(r"(\d+)(\w*)", lambda m: " " + glue(c(m[1]), m[2]) + " ", re.sub(r"(?<=\d)\s?[-–]\s?(?=\d)", " ", t))


def _turkish(t: str) -> str:
    c, o, d = (lambda s: cardinal(int(s), "tur")), (lambda s: ordinal(int(s), "tur")), L["tur"]
    t = re.sub(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+(?!\d)", lambda m: m[0].replace(".", ""), t)       # 10.000
    t = re.sub(r"%\s?(?=\d)", "yüzde ", t)
    t = re.sub(r"(\d+)\s?([½¼¾])", lambda m: f"{c(m[1])} {'buçuk' if m[2] == '½' else d['frac'][m[2]]}", t)
    t = re.sub(r"[½¼¾]", lambda m: d["frac"][m[0]], t)
    t = re.sub(r"(?<!\d)(\d{1,2})[:.](\d\d)(?!\d)", lambda m: c(m[1]) + ("" if m[2] == "00" else
               " " + ("sıfır " if m[2][0] == "0" else "") + c(m[2])), t)
    t = re.sub(r"(\d+),(\d+)", lambda m: f"{c(m[1])} virgül {c(m[2])}", t)
    t = re.sub(r"(\d+)\.(?=\s[a-zçğıöşü])", lambda m: o(m[1]), t)                                  # 19. yüzyıl
    t = re.sub(r"(?<=\d)\s?[-–]\s?(?=\d)", " ", t)
    return re.sub(r"(\d+)(?:['’](?=\w))?(\w*)", lambda m: " " + c(m[1]) + m[2] + " ", t)


# Turkish codes written as letters and numbers together, the way they are said aloud
CODES = [(r"\bA\(H5N1\)", "a he beş ne bir"), (r"\bH5N1\b", "he beş ne bir"), (r"\b4x4\b", "dörde dört"),
         (r"\b(\d+)\s*x\s*(\d+)\s*mm\b", r"\1 çarpı \2 milimetre")]


def say_codes(text: str) -> str:
    for pattern, words in CODES:
        text = re.sub(pattern, words, text)
    return text


def say_numbers(text: str, lang: str) -> str:
    """The text with every number in words; text without digits comes back unchanged."""
    if not re.search(r"[\d½¼¾]", text):
        return text
    t = text.replace("\u00a0", " ").replace("\u202f", " ")
    t = _turkish(say_codes(t)) if lang == "tur" else _turkic(t, lang)
    t = re.sub(r"\s+([.,!?;:)])", r"\1", " ".join(t.split())).replace("( ", "(")
    if re.search(r"\d", t):
        raise ValueError(f"a number was left unread: {text!r} -> {t!r}")
    return t


def misread(entry: dict) -> bool:
    """A clip made before numbers were spelled out: its text has digits the voice skipped."""
    return bool(re.search(r"[\d½¼¾]", entry.get("text", ""))) and not entry.get("numbers")


if __name__ == "__main__":
    print(say_numbers(" ".join(sys.argv[2:]), sys.argv[1]))
