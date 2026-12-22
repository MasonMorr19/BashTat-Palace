# Russian Mind · Nature walk

Choose **Russian Mind → Palace → Nature walk**. The birch grove, island crossing
and meadow trail are imagined memory scenes, not claims about real sites.
Each Perch pairs two concepts in each of six views. In Explorer, **Compare voices**
plays the other three languages without moving your place or recording a review.

[words.tsv](words.tsv) holds individual headwords, short English sense labels
and source page numbers. [perches.json](perches.json) orders the scenes and
holds original art prompts. Edits here do not require renumbering any older walk.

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
The same art is reused across languages so there are 18 images, not 72.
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
