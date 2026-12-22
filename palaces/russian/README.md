# Russian Mind · two illustrated walks and dictionary comparisons

Choose **Russian Mind → Palace → Nature walk**. The birch grove, island crossing,
meadow trail, mountain spring, winter field and village orchard are imagined memory
scenes, not claims about real sites. Each Perch pairs two concepts in each of seven
views (the seventh, 👂 Listen, added 2026-12-22). In Explorer, **Compare voices**
plays the other three languages without moving your place or recording a review.

[words.tsv](words.tsv) holds individual headwords, short English sense labels
and their source: `book` with a page number (the local volume), or `bank` for a pair
from the open, twice-checked word bank [bank.tsv](../../app/data/russian/bank.tsv)
(`tools/ru_ba_bank.py`, Russian + English Wiktionary and Apertium; see the main README). [perches.json](perches.json) orders the scenes and
holds the Nature art prompts. [everyday.json](everyday.json) adds a home,
market, schoolroom, kitchen table, town library, street fair and holiday table. Edits here do not require renumbering any older walk.

## From Russian–Bashkir to all four Minds

[comparisons.tsv](comparisons.tsv) holds 24 selected additional nouns. Run
`python tools/scan_rus_bash.py "path/to/local/dictionary/folder"` with PyMuPDF
to repeat discovery. The scanner reads one copy of volume I, not all overlapping
splits. It counts possible headings and simple first equivalents; neither
count is a verified dictionary size. Companion texts provide spelling
occurrences, not proof of a translation. Image-only pages need separate OCR.
An optional `--out` path outside Git saves **unverified leads**. The scanner
does not change the palace or import them. For each published comparison,
check the Russian sense and page, the matching independent lexicon senses,
and the Tatar–Bashkir and Turkish–Tatar links before selecting it.

The [Tatar–Bashkir](../../app/data/net/twins.json) and
[Turkish–Tatar](../../app/data/net/twins_tur_tat.json) sets are Apertium data,
not entries from the Russian volume. The three separately credited open
lexicons provide a second check on the selected English sense. For Russian
look up the headword in the Russian section of the linked Wiktionary below.

## Spoken practice and examples

The question and noun-substitution answers are original **practice lines**,
not quotations. Pattern references:

* Bashkir: [lesson 5](https://kitaptar.bashkort.org/storage/files/Башкирский%20язык%20за%2025%20уроков.pdf#page=28), [grammar, p. 11](https://kitaptar.bashkort.org/files/Грамматика%20башкирского%20языка%20для%20изучающих%20язык%20как%20государственный.pdf#page=11).
* Tatar: [question forms](https://edu.tatar.ru/upload/storage/org4606/files/программа%20на%20тат_яз.pdf#page=27), [dialogue dictionary](https://edu.tatar.ru/upload/storage/org4262/files/Словарик%20с%20диалогами.pdf#page=3).
* Turkish: [A1 examples](https://piktes.gov.tr/linkler/turkce_dil_programi.pdf#page=232), [demonstratives](https://turkishmasterclass.com/tr/yazilar/bu-su-o).
* Russian: [basic interrogatives](https://elon.io/learn-russian/lexicon/896267/что-это-это-книга.), [chapter 2](https://elearnrussian.com/PDFs/EURO_2012_-_Chapter_02.pdf#page=2).

**Words in context** is different: its optional examples come from
[FLORES+](https://huggingface.co/datasets/openlanguagedata/flores_plus)
(CC BY-SA 4.0). The app labels the split and row ID, highlights the selected
forms, and links to the original context. Translations may paraphrase each
other. They are not training data. Respect the dataset access conditions;
do not upload the local pack or re-host its contents for web crawlers.
With authorized `dev/rus_Cyrl.jsonl` and `devtest/rus_Cyrl.jsonl` cached
at the revision in [build_usage.py](../../tools/build_usage.py), install
`huggingface_hub` and run `python tools/build_usage.py`. It works offline,
matching the example IDs already held in the three Turkic datasets. Open
Explorer from disk or use BashTat.bat. The optional pack is git-ignored.

## Sources and scope

* The Russian headword, the selected Bashkir equivalent and the page column
  refer to the learner's *Russian–Bashkir Dictionary*, volume I (А–О, Ufa,
  2005). Use the printed page, not the page within a split file. The original
  PDFs, extracted text, definitions and examples are not distributed here.
* For Bashkir use the matching spelling in the [open lexicon](../../app/data/bashkir/lexicon.json)
  (SMOL/GATITOS or Wiktionary via Kaikki). For Tatar, compare the
  [Tatar–Bashkir word pairs](../../app/data/net/twins.json) with the
  [Tatar lexicon](../../app/data/tatar/lexicon.json) and the Russian–Tatar
  entries at [speak.tatar](https://speak.tatar/). Additional Tatar checks
  for entries with sparse English coverage: [branch](https://speak.tatar/ru/dict/rus-tat/vetka/),
  [moss](https://speak.tatar/en/dict/rus-tat/moh/), [nut](https://speak.tatar/ru/dict/rus-tat/oreh/),
  [island](https://ru.wiktionary.org/wiki/утрау), [bridge](https://speak.tatar/ru/dict/rus-tat/most/),
  [shore](https://speak.tatar/en/dict/rus-tat/bereg/), [oar](https://speak.tatar/ru/dict/tat-tat/ishkak/in-other-dicts/),
  [deer](https://speak.tatar/ru/dict/rus-tat/olen/) and [ant](https://ru.glosbe.com/ru/tt/муравей).
  A translation link in
  the nature walk means the pictured sense only, not common ancestry.
* Turkish: [local Turkish lexicon](../../app/data/turkish/lexicon.json) and
  [Tureng](https://tureng.com/en/turkish-english/). In particular, see
  [moss](https://www.zargan.com/tr/q/yosun-ceviri-nedir), [woodland moss](https://www.seslisozluk.net/kara-yosunu-nedir-ne-demek/),
  [nut](https://tureng.com/en/turkish-english/nut), [edible nut](https://kelime.com/kelime/nut/63335443101dea5b8e0eae2d-6333544336cd6ff942a18063/en),
  [tree bark](https://www.turkceogretimi.com/dosyalar/turkdillerininsiniflandirmasi.pdf#page=24)
  and [deer](https://dictionary.cambridge.org/dictionary/english-turkish/deer).
  Russian: Russian entries at
  [Wiktionary](https://en.wiktionary.org/) and the bilingual dictionary above.
  The source and licence metadata for the open datasets live with their entries.
* English selects one sense per picture: bark on a tree, not a dog's bark;
  a bank of a lake, not a financial institution. A recording is synthetic
  practice audio, not a native-speaker endorsement. The Russian model uses
  е where its tokenizer cannot encode ё; display spellings retain ё.

## Making media

Use [nature_media.bat](../../nature_media.bat) with the existing local MMS
and SD-Turbo caches. [stop_nature.bat](../../stop_nature.bat) pauses after
the current item. Restart the same launcher to fill missing items. The gallery
and log are local, under `palaces/nature_now.html` and `palaces/nature_media.log`.
No model download, upload, or automatic Git push is part of the job.

The gallery pairs each painting with both English cues and eight audio buttons.
The same art is reused across languages: 36 pictures, 288 word placements
and 292 question/answer recordings. A shared recording can serve several cards.
Current models: `stabilityai/sd-turbo` and `facebook/mms-tts-{bak,tat,tur,rus}`.
Generated art is a mnemonic; it need not show every object literally.

## Checking the learner's dictionary (optional)

With PyMuPDF installed, from the repository root run
`python tools/check_rus_bash.py "path/to/local/dictionary/folder"`.
The four non-overlapping files must be named `Rus-Bash Dictionary pg 1-200.pdf`,
`Rus-Bash Dictionary pg 201-400.pdf`, `Rus-Bash Dictionary pg 401-600.pdf`
and `Rus-Bash Dictionary pg 601-808.pdf`. The checker normalizes the legacy font
in memory and checks word pairs against their page references. It does not
verify English meanings, copy pages or upload anything.
