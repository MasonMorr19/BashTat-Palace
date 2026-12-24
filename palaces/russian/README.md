# Russian Mind · three illustrated walks and dictionary comparisons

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

[book_companions.tsv](book_companions.tsv) gives the 252 words of the book stations their Bashkir, Tatar and
Turkish partners (171, 165 and 211 words). Each partner names its sources: Russian Wiktionary, English
Wiktionary (both CC BY-SA), the Apertium dictionaries (GPL-3.0), this app's dictionary and the word bank.
One source means "likely, not confirmed"; and the app's dictionary is itself mostly Wiktionary, so it is only a
half-independent check. An empty cell means no source gave a partner that fits the sense. Each word card in the book
rooms shows its partners with ▶ to hear them; ° marks a partner with one source so far.

## 🚂 Journey across Russia (2026-12-23): real places

[russia.json](russia.json) is the third walk: nine real places, seven pictures each, 126 words from the
open word bank (all four languages). The scenes are pictures to remember words by; the facts behind them:

| Place | What the rooms show | Sources |
|---|---|---|
| BRICS summit hall, Kazan | Kazan hosted the 16th BRICS summit, 22–24 October 2024: flags, documents, an agreement, an interpreter | [The Moscow Times](https://www.themoscowtimes.com/2024/10/24/how-russia-courted-the-global-south-at-brics-summit-a86798), [European Parliament Think Tank](https://epthinktank.eu/2024/11/08/outcome-of-the-16th-brics-summit-in-kazan-russia/) |
| Veliky Novgorod | the kremlin, birch-bark letters dug from the town's soil, and the bylina of Sadko, the Novgorod merchant and harp player under the sea | [Wikipedia: Birch bark manuscript](https://en.wikipedia.org/wiki/Birch_bark_manuscript), [History of Information](https://historyofinformation.com/detail.php?entryid=4685), [Wikipedia: Sadko](https://en.wikipedia.org/wiki/Sadko) |
| Omsk | the regional fine arts museum named after Mikhail Vrubel, who was born in Omsk (1856) | [Wikipedia: Mikhail Vrubel](https://en.wikipedia.org/wiki/Mikhail_Vrubel), [Tretyakov Gallery Magazine](https://www.tretyakovgallerymagazine.com/node/8265) |
| Tomsk | Tomsk State University, the oldest university in Siberia (founded 1878), and the city's carved wooden houses | [TSU history](https://en.tsu.ru/about/history.php), [Wikipedia: Tomsk State University](https://en.wikipedia.org/wiki/Tomsk_State_University) |
| The Volga | the Volga as "mother" in folk song, the Song of the Volga Boatmen and Repin's painting *Barge Haulers on the Volga* (1870–73) | [Wikipedia: Song of the Volga Boatmen](https://en.wikipedia.org/wiki/The_Song_of_the_Volga_Boatmen), [Wikipedia: Barge Haulers on the Volga](https://en.wikipedia.org/wiki/Barge_Haulers_on_the_Volga) |
| A youth forum on the future | a generic youth forum (volunteers, professions, a race, a model rocket); not one named event | ours |
| Russian Energy Week, Youth Day (Moscow) | the forum's 2026 edition ran 14-16 October in Moscow, main venue the Manege Central Exhibition Hall, Youth Day on 16 October, organised by the Roscongress Foundation ([TASS](https://tass.com/economy/2103433); the owner's own badge and photos, kept private). The rooms are our own scenes; no attendee is shown or named | TASS + owner's photos |
| Rishat Tukhvatullin on tour | the tenor from Bashkortostan who sings in Tatar, Bashkir and Russian; his tour "15 лет с вами" (15 years with you) plays across Russia | [Stuki-druki biography](https://stuki-druki.com/authors/tuhvatullin-rishat.php), [Yandex Afisha tour page](https://afisha.yandex.ru/togliatti/concert/rishat-tukhvatullin-tour), [culture.ru](https://www.culture.ru/events/5454870/koncert-rishata-tukhvatullina-15-let-s-vami) |
| Stars of the Urals and the Volga | **AY YOLA**, the Ufa ethno-pop trio (formed 2024) whose "Homay" (2025, from the album *Ural-Batyr*; Homay is the bird maiden of the epic) topped charts across the region; **Andrey Gubin**, the pop singer born in Ufa (1974), whose first hit was "Мальчик-бродяга" (Nomad Boy); **Rinat Rakhmatullin**, the Tatar singer-songwriter (born 1970), known for "Тукта, яңгыр" (Stop, rain); **USAL** (Усал), a Tatar-language rapper of the Kazan scene, listed among the new stars of Tatar culture (one source so far; his name is also a Tatar word, усал "fierce") | [Znanie: AY YOLA](https://znanierussia.ru/articles/AY_YOLA_(трио)), [Profile](https://profile.ru/news/culture/bashkirskaya-etno-gruppa-ay-yola-poboretsya-za-premiju-gremmi-1913380/); [Wikipedia: Andrey Gubin](https://en.wikipedia.org/wiki/Andrey_Gubin), [RBC](https://www.rbc.ru/person/6acf9456c2c051d439ceded4); [24SMI: Rinat Rakhmatullin](https://24smi.org/celebrity/464052-rinat-rakhmatullin.html), [AB News](https://abnews.ru/volga/news/bashkortostan/2026/6/1/rinat-rahmatullin-priznalsya-chto-ne-vse-pesni-gotov-slushat); [Business Online: USAL](https://www.business-gazeta.ru/article/644966) |
| Classics of Tatar and Bashkir music | **Salih Saydashev** (1900–1954), Kazan composer, the first to bring orchestra and choir into Tatar music; **Zagir Ismagilov** (1917–2003), Bashkir composer of the opera *Salawat Yulayev*; **Ilham Shakirov**, "the nightingale of the Tatar people", whose songs include "Китмә, сандугач" (Don't go, nightingale). Old and new side by side: yesterday's radio, today's phone | [Tatarstan National Library: Saydashev](https://kitaphane.tatarstan.ru/eng/saidashev/bio.htm), [Realnoe Vremya](https://m.realnoevremya.com/articles/5947-how-to-listen-to-salikh-saydashev-on-streaming-services); [Wikipedia: Zagir Ismagilov](https://en.wikipedia.org/wiki/Zagir_Ismagilov), [Wikipedia: Salawat Yulayev (opera)](https://en.wikipedia.org/wiki/Salawat_Yulayev_(opera)); [World Tatar Congress: Ilham Shakirov](https://tatar-congress.org/en/news/the-nightingale-of-the-tatar-people-6-facts-about-the-life-and-work-of-ilham-shakirov/), [Tatarstan Ministry of Culture](https://mincult.tatarstan.ru/eng/index.htm/news/1580573.htm) |

The musicians are named at the owner's request (2026-12-23); the pictures show no one's likeness. "The Volga as mother" (Волга-матушка) is from the
songs, and the mother picture is a folk image, not a fact.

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
