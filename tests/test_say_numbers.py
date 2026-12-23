"""Numbers must reach the voices as words: the offline voices have no digits and skipped them."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from say_numbers import cardinal, misread, ordinal, say_numbers  # noqa: E402

CASES = {
    "tat": {
        "Миңа 21 яшь.": "Миңа егерме бер яшь.",
        "1453 елда": "мең дүрт йөз илле өченче елда",          # a year is an ordinal
        "10 ел буена": "ун ел буена",                           # ten years is not
        "2020 елга": "ике мең егерменче елга",
        "16-нчы гасырда": "уналтынчы гасырда",
        "3 октябрьдә": "өченче октябрьдә",
        "10нан 15кә кадәр": "уннан унбишкә кадәр",
        "5:00 гә кадәр": "бишкә кадәр",                         # the ending fits the word, not the typing
        "340 дан 500 гә": "өч йөз кырыктан биш йөзгә",
        "сәгать 8:30": "сәгать сигез утыз",
        "12,8 км": "унике бөтен уннан сигез километр",
        "17 000 утрау": "унҗиде мең утрау",
        "83 км/сәг": "сәгатенә сиксән өч километр",
    },
    "bak": {
        "11 йыл": "ун бер йыл",
        "1649 йылда": "мең алты йөҙ ҡырҡ туғыҙынсы йылда",
        "18-се быуат": "ун һигеҙенсе быуат",
        "45-е": "ҡырҡ бише",
        "3850 км² майҙанды": "өс мең һигеҙ йөҙ илле квадрат километр майҙанды",
        "93%-ы": "туҡһан өс проценты",
    },
    "tur": {
        "15 dakika": "on beş dakika",
        "17 Ağustos 1999": "on yedi Ağustos bin dokuz yüz doksan dokuz",
        "1923'te": "bin dokuz yüz yirmi üçte",
        "19. yüzyılda": "on dokuzuncu yüzyılda",
        "%50": "yüzde elli",
        "10.000 kişi": "on bin kişi",
        "saat 8:30": "saat sekiz otuz",
    },
}
INDEXES = {"tat": "palaces/tatar/audio_tat/index.json", "bak": "palaces/bashkir/app/audio_bak/index.json",
           "tur": "palaces/turkish/audio_tr/index.json"}


class SayNumbers(unittest.TestCase):
    def test_examples(self):
        for lang, cases in CASES.items():
            for text, want in cases.items():
                self.assertEqual(say_numbers(text, lang), want, lang)

    def test_every_number_to_10000_has_words(self):
        for lang in CASES:
            said = [cardinal(n, lang) for n in range(10001)]
            self.assertEqual(len(set(said)), len(said), lang)
            for n in range(1, 2101):
                self.assertNotEqual(ordinal(n, lang), cardinal(n, lang))

    def test_text_without_digits_is_untouched(self):
        self.assertEqual(say_numbers("Сәлам,  дөнья!", "tat"), "Сәлам,  дөнья!")

    def test_every_recorded_text_can_be_said(self):
        for lang, f in INDEXES.items():
            for e in json.loads((ROOT / f).read_text(encoding="utf-8")).values():
                self.assertNotRegex(say_numbers(e["text"], lang), r"\d", e["text"])

    def test_no_clip_skips_its_numbers(self):
        for lang, f in INDEXES.items():
            bad = [e["text"] for e in json.loads((ROOT / f).read_text(encoding="utf-8")).values()
                   if misread(e) or re.search(r"\d", e["said"])]
            self.assertEqual(bad, [], f"{lang}: run its recorder with --numbers")


if __name__ == "__main__":
    unittest.main()
