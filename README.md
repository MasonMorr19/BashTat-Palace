# BashTat Palace

**BashTat** (БашТат) is one offline study app for **Bashkir**, **Tatar**,
**Turkish** and **Russian**. Each Mind keeps its own progress and recordings.

## Four Minds side by side

Open [Words in context](explorer/index.html#contexts) for four aligned columns:
Bashkir, Tatar, Turkish and Russian. Search in any of those languages or English.
**Dictionary finds** has 24 selected comparisons; **All** adds the 182 painted
walk concepts. The 24 comparisons do not add duplicate Review cards.

**In context** adds 12 real examples when the optional local FLORES+ pack
is present. Highlighting shows the word form in each sentence. Press a
headword to hear it. Full aligned examples are **not** part of the new
comparison data shipped in the single-file export. See the
[source and rebuild notes](palaces/russian/README.md).

## Everyday life and Nature walk

Open [Everyday life](explorer/index.html#everyday/russian/home) for a house,
covered market, schoolroom, kitchen table, town library, street fair and holiday table, or [Nature walk](explorer/index.html#nature/russian/grove)
for the birch grove, island crossing, meadow trail, mountain spring, winter field and village orchard.
Each place has **seven** painted scenes (🦅 Eagle's eye, 🚪 Gate, 🛤️ Path, ❤️ Heart, ✋ Close-up,
👂 Listen, 🔭 Lookout) with two words apiece: 14 words a place, 182 in all. Press **Listen** for the active Mind, expand **Compare voices** to
hear the other three, or switch Minds while keeping your place in the scene.
The paintings are memory cues, not identification guides.

Use **Ask & answer** for a short model exchange. **Listen & choose** hides
the transcript until you answer; **Say it first** prompts you to answer aloud
before selecting a word. Neither listens to your microphone. Retry only the
words you missed, without changing the regular Review schedule.

| Mind | New in Everyday life | Returning words | Unique review cards in total |
|---|---:|---:|---:|
| Bashkort | 33 | 3 | 342 |
| Tatar | 21 | 15 | 559 |
| Turkish | 25 | 11 | 659 |
| Russian | 36 | 0 | 182 (with the 2026-12-22 places) |

The thirteen Perches are shared across languages. The street fair and the holiday table
(2026-12-22) were inspired by Ufa vlog episodes about a street fair and Bashkir and Tatar food; they are
imagined scenes, and their words come from the open word bank below.

**🚂 Journey across Russia** (2026-12-23) is a third shared walk of seven *real* places: the BRICS summit
hall in Kazan (2024), Veliky Novgorod (birch-bark letters, Sadko), Omsk's Vrubel art museum, Tomsk's
university, the Volga in song and painting, a youth forum on the future, Rishat Tukhvatullin's concert tour, modern stars (AY YOLA, Andrey Gubin,
Rinat Rakhmatullin, USAL) and classics (Salih Saydashev, Zagir Ismagilov, Ilham Shakirov); musicians named at the
owner's request. 63 pictures, 126 new words in all four languages (Russian 308 in all),
each recorded in four voices. Facts and sources: [palaces/russian/README.md](palaces/russian/README.md).

### Where new Russian–Bashkir pairs come from: the open word bank

The learner's Russian–Bashkir volume is copyrighted, so it is only a local check (`tools/check_rus_bash.py`,
words with a `page` in [words.tsv](palaces/russian/words.tsv)). New words come from
[`app/data/russian/bank.tsv`](app/data/russian/bank.tsv), made by `python tools/ru_ba_bank.py --kaikki <file>`
from the [kaikki.org extraction of Russian Wiktionary](https://kaikki.org/ruwiktionary/) (CC BY-SA). A pair is kept
only when two independent sources agree: Russian Wiktionary's translation table gives the Bashkir word, **and**
English Wiktionary (our Bashkir lexicon) glosses that Bashkir word with one of the Russian word's English
translations. The Tatar word is the Apertium tat-bak twin, kept only if Russian Wiktionary or the Tatar lexicon
agrees; the Turkish word comes from Russian Wiktionary and must match the Turkish lexicon or the Apertium tur-tat
twin. Each row's `checks` column says which checks it passed. 1,297 pairs pass; 694 also have Tatar and Turkish,
a ready pool for new rooms and picture prompts. Walk words taken from it have `source` = `bank` (the app shows
"Wiktionary ru + en · Apertium"); `tools/nature_walk.py` refuses a `bank` word that is not in the bank. The
[Russian source notes](palaces/russian/README.md) explain the selected
dictionary entries and page numbers. The four-language material supplements
the original walks without changing the existing Vault station IDs. The
Russian Mind starts with these scenes, its own review queue and dictionary;
language-specific courses like the Tatar Verb Lab remain in their own Minds.

Run [nature_media.bat](nature_media.bat) to fill missing clips and paintings
offline with cached MMS voices and SD-Turbo. The launcher opens the live
gallery, logs progress and refreshes the generated browser files. Pause with
[stop_nature.bat](stop_nature.bat) and restart the same launcher to resume.
Use `python tools/nature_media.py --list` to count gaps without running models.
Run only one media job at a time. No PDFs, cloud inference or account login
are needed to study.


Coding agents (Codex, Claude Code): start with [AGENTS.md](AGENTS.md) for the layout, the checks and the rules.

## The four Minds

**BashTat is the enhanced memory palace app** (the Bashkir one with the Four Birds, Golden Light, Ural-Batyr, Review, BashkortNet...), now holding four palaces. Pick **🦅 Bashkort Mind**, **🕌 Tatar Mind**, **🌹 Turkish Mind (Gül)** or **🌲 Russian Mind** at the top of the sidebar; each keeps its own progress.

**🌹 Turkish Mind (Gül)** (new, December 2026) walks İstanbul → Kocaeli → Düzce → Bursa → Troy → İzmir → Konya → Ankara →
Batman → Ağrı Dağı → Trabzon → Kazan → Sinop: 13 loci, 61 stations, 610 words, 329 of them with their Tatar equivalent,
31 pook places (landmarks, mosques, churches, a monastery, a palace and a fortress among them) (room 📍 Pook places), a 🎶 Şiir ve Şarkı room of songs and poets, and a 📇 Verb Sheet (46 verbs × 7 tenses, filled in from the vault) ("Burada … var."). Kazan is the bridge to Tatar Mind; Sinop is the special last place, the
harbour of peace, where the walk ends on *gül* (rose). It has the shared rooms for now (Palace, Audio Dictionary, Review, TürkNet, World TV…);
its own Verb Lab, dictionary, StoryMap, recorded voice and browser tab come next. Its master copy is the Obsidian **Türkiye Vault** (`palaces/turkish/Türkiye Vault/`, start at *00 Gül*): edit it, then run
`python tools/turkish_vault.py build` and `python tools/build_turkish_mind.py` (or double-click `build_turkish.bat`, which does both, checks, and starts the app). Details: [`palaces/turkish/README.md`](palaces/turkish/README.md). Plan for the next steps (Verb Lab, dictionary, StoryMap, voice, browser tab) with layouts: [`docs/turkish-plan.md`](docs/turkish-plan.md).
Working offline (commit now, push later), the painter, and which Hugging Face models help: [`docs/offline-and-huggingface.md`](docs/offline-and-huggingface.md).

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The laptop and Streamlit Community Cloud (main file `streamlit_app.py`) run **the same file**, so they always match. `tests/test_app.py` opens every room in both palaces and fails on any error.

| | Bashkort Mind | Tatar Mind |
|---|---|---|
| Palace walk | 11 loci (Өфө, Шүлгәнташ, Ямантау... and the upper Ağiҙel) | 14 wings, 33 Vault stations + 21 study scenes |
| Original walks, excluding Nature (unique / placements) | 282 / 287, all with audio | 505 / 536, all with audio |
| TV channel | 📺 Bashkort Mind Media (5 channels, 1 with a stream from the IPTV repo; playlist download) | 📺 Tatar Mind TV (ТНВ to find) |
| Own rooms | Golden Light, Independence, Four Birds, Ural-Batyr, Geography, Alphabet, Sentence Builder, Cultural Context, Truth Unveiled, Eleven Pillars | Verb Lab (149 verbs: chart, drills, chains, rules), Grammar, Сәлам course, Lectures & Books |
| Shared rooms | Palace, Audio Dictionary, Review, Net Explorer, Sacred Practice, Your Journey, World TV, Study files, Settings | same |

**Station vocabulary.** Search and Review count a word once per language even when
the walk visits it twice. Two Fountains, Three Shikhans and Seven Girls now have
40, 29 and 28 cards. Five words return from other stops; 18 senses were selected
from both Google SMOL/GATITOS (CC BY 4.0) and Wiktionary via Kaikki (CC BY-SA 4.0).
See [the lexicon](app/data/bashkir/lexicon.json) for entries, credits and URLs,
and [the Bashkir builder](tools/build_bashkir_mind.py) for the selected meanings.
The builder also disambiguates nine reused IDs so matching search results
don't share audio button keys in Streamlit.
The [74 additional cards](tools/bashkir_station_cards.tsv) give the original
prompt, study spelling, selected English sense and two source references.
60 prompts retain their spelling. For the other 14, the **study** column is
what to learn, not a claim that both forms are valid. For example, the two
mountain cards use Йөрәктау and Ҡуштау. Where the original was ambiguous,
we chose a related, sourced word for the scene (ҡурсау → ҡурғау,
эҫ → эҫе, сағыш → һағыш) rather than glossing the unclear form.
Йөрәктау and нимә? have new locally synthesized clips. The archived import
is unchanged. See the [source key](#bashkir-card-sources) below.

The single-file player tries the ZIP's adjacent clips and then the checkout's
parent folder before using an online fallback.

The [Tatar builder](tools/build_tatar_mind.py) places 63 previously unassigned
Vault words and promotes 27 existing Grammar expressions to study cards.
Question Corner, Connector Corner and Question Words now have 5, 12 and 13 cards.
The two bound suffix pairs stay under “Say it here.” Another 194 previously
unplaced words now have [21 short scenes](tools/tatar_study_stations.json)
within the existing wings. Try **Use cases → The kitchen pantry**,
**Description → Open wardrobe**, or **Direction → On the platform**.
These are practice scenes, not new geographic claims. They reuse the Vault's
meanings and audio and leave earlier station numbers and review keys intact.

After changing station vocabulary, run the relevant builder then refresh dependents:

```sh
python tools/build_bashkir_mind.py
python tools/build_tatar_mind.py
python tools/build_perches.py
python tools/paint/make_prompts.py
python tools/build_net.py
python tools/build_explorer.py
```

Use `--check` on each to verify without writing. The imported Bashkir cards and
the Tatar Vault remain the originals; don't hand-edit the generated app data.

### Bashkir card sources

Each number after a book letter is the **PDF viewer page**, counting from 1,
not the printed page. English glosses select a sense; they are not exhaustive.

| Key | Reference |
|---|---|
| A | [Bashkir–Russian / Russian–Bashkir dictionary, 2018](https://kitaptar.bashkort.org/book/5051) |
| B | [Bashkir–Russian / Russian–Bashkir dictionary, 2017](https://kitaptar.bashkort.org/book/5214) |
| C | [Bashkir–Russian dictionary and phrasebook, 2015](https://kitaptar.bashkort.org/book/5232) |
| D | [Bashkir–Russian dictionary, 1958](https://kitap.bashkort.org/storage/files/Башҡортса-русса%20һүҙлек.pdf) |
| S / W | [Local lexicon](app/data/bashkir/lexicon.json), SMOL/GATITOS or Wiktionary respectively; look up the study spelling without the question mark. |
| noon / ecology | Russian–Bashkir entries for [полдень](https://speak.tatar/en/dict/rus-bak/polden-1/) and [экология](https://speak.tatar/en/dict/rus-bak/ekologiya/) |
| last / minute | [Gloss for “final”](https://ru.glosbe.com/ru/ba/последний,%20конечный,%20завершающий,%20заключительный) and [usage in “at the last minute”](https://tarat.ru/ru/targema/word/ru/ba/19462) |
| hills / school54 | [Geography article on the shikhans](https://sciencejournals.ru/view-article/?a=IzvRGO2303011Smirnov&j=izvrgo&n=3-4&v=155&y=2023) and [grade 5 Bashkir textbook, PDF p. 54](https://www.school39.ru/wp-content/uploads/2017/11/bash_yazik_for_5_klass_hajin.pdf#page=54) |

Tatar Mind gets its own versions of the Bashkir-only rooms as their Tatar content is written (see `docs/PLAN.md`).

**BashTat in one file:** `web/bashtat.html` runs in any browser with no install
(all four palaces: Bashkort, Tatar, Turkish and Russian Mind; the walk, word cards with beats and Listen, a gentle Leitner
review with boxes resting 1, 2, 4, 8 and 16 days, the Tatar Verb Lab, and the TV
list). The app's "📥 Study files" room downloads it, or a zip with every clip
(Bashkir, Tatar, Turkish and Russian) and the 36 walk pictures. The Anki deck and study PDF include all four Minds. **This browser app is
the one BashTat app** (user's choice, 2026-12-20): every Streamlit room has moved into
it (PRs 66-77), with the Streamlit look. The Streamlit app still runs and stays until
you decide to retire it.

**BashTat on the web (claude.ai artifact):** https://claude.ai/artifact/SphZKsrzVT8x41VDXPYuMo
is the same browser app (Bashkort, Tatar, Turkish and Russian Mind) with every clip and picture, for any phone or computer. Its version
(`tools/artifact/VERSION`, V_1, V_1.1 ...) shows under the title. Build it with
`python3 tools/build_artifact.py` (bumps the version; `--same` keeps it; needs ffmpeg and Pillow),
then upload the folder with the artifact tool's `publish_files` (slug `d11d6b04-65ad-4720-8539-e897d5ec35fe`,
at most 256 files and 64 MiB a call; the first call with mode `replace`). Differences from the PC app, on purpose:
- One artifact version may hold at most 256 MiB and 512 files, so clips are re-encoded from 24 to 16 kbps mono
  and packed into `audio/<palace>-NN.mp3` bundles (about 1.5 MB each, fetched the first time a ▶ needs one),
  and pictures are re-saved at JPEG quality 72 and packed into `pictures/pics-NN.json`
  (`tools/artifact/packs.js` serves both). The 🔁 alternate pictures (`.v1.jpg`) are left out.
  FLORES+ example-sentence clips (long news lines, ~60 MB) are left out since V_1.1, unless a Perch room quotes the line;
  they still show as text and ▶ uses the browser's voice. Tatoeba sentences, words, lines and verb forms keep their clips.
  The build stops within 8 MiB of the size limit or past 500 files (V_1: 168 files, 242 MiB; V_1.1: 130 files, 191 MiB; V_1.2: street fair and holiday table).
- Only files already in this public repo go in, and the build stops if a blocked name appears.
- PC-only parts (saving words to the inbox folder, ▶ jobs, private texts, downloads) do not work there;
  your progress stays in your own browser.
- The page starts private; the owner makes it public with Share on its page.
- Phones (V_1.3): every room fits the screen width (checked at Pixel 7 size, no sideways scrolling), Perch tables become
  stacked cards with full-width pictures, walk words sit two to a row, and buttons are at least 40 px tall on touch screens.
- Hidden on the web copy only (owner's choice 2026-12-23): Eleven Pillars, Study files, Add word, Text hunt, Independence
  and Truth Unveiled (`HIDE` in `tools/build_artifact.py`). Since V_1.10 also Sacred Practice, Radio & podcasts and
  TV & World TV, whose lists are emptied in the web `data.js` (owner's choice, to leave room for more stations).
  The PC app and Streamlit keep every room.
- Since V_1.11 the web copy also leaves out the recordings of the dictionary's example sentences (Tatoeba as well as
  FLORES+; Tatar alone was about 41 MB), unless a walk, station or Perch also says the line. The sentences still show and
  ▶ uses the browser's voice; the PC app and Streamlit keep every recording (owner's choice, 2026-12-23).
- For visitors (V_1.9): the web copy opens with a short 👋 welcome (what BashTat is, how to walk a place, live counts),
  closed with one button and brought back from Settings. Settings there leaves out the PC picture and ▶ helper tools
  (`window.BASHTAT_WEB`).

**Mind maps (`docs/mind-maps.html`, 2026-12-23):** `python3 tools/mind_map.py` draws one map per palace of everything built
(every locus with its stations and Perches and their word counts, read from `explorer/data.js`) and one of the places planned
next (`app/data/shared/mind_map.json`: ★ the owner's own picks, then brainstorm ideas; facts unchecked until built), plus the
shared walks and the river road Ağiҙel → Kama → Idel. Take a place out of `mind_map.json` once it is built.

**Tatar verbs in the browser (Verb Lab tab):** 📊 a chart of any verb, 7 tenses ×
6 persons, yes or not, every form split into coloured pieces (stem, not, tense,
person) and spoken when tapped; 🧱 build a form from tiles (one tile is a wrong-harmony
twin); ✍️ fill in all six persons; 🔍 spot the mistake (the wrong form breaks a real
rule: one stem for every ending, or the wrong vowel harmony); 🎡 the verb wheel
(spin verb, tense, person, say it, reveal); 📜 the verb list with pegs, chains and
rules, and a 🌉 Bashkir bridge line from your notes. The 149 verbs come from `tools/build_verbs.py`, which merges the vault's
principal parts, the Verb Lab pegs, both your worksheets (incl. 30 compound verbs
with their glosses), the Present-Tense Studio and the Verb Volvelle into
`app/data/tatar/verbs.json` (`--check` in health). Every form comes from ONE engine,
`tools/tatar_verbs.py`, copied line for line to `explorer/verbs.js`;
`tests/test_tatar_verbs.py` checks both against a hand-checked answer table
(`tests/fixtures/tatar_verbs.json`) and against each other for every verb. See
`docs/tatar-verb-engine.md` for where the older engines disagreed and why. The
engine also matches your own Super Guide and Studio charts form for form (89 sets),
your Verb Volvelle (224 of 224) and your worksheet engine (574 of 576), and its "will"
and future rules follow Burbiel's *Tatar Grammar* (§968-971), used to check, not copied.

**Audio everywhere:** every 🔊 in the browser app (Verb Lab, Grammar, Sentences, Map popups)
first looks for a real recording of that exact text (`clips` in `explorer/data.js`, built from
each palace's `index.json`); only texts with no recording use the browser's Russian voice, and if
the browser has no Russian voice a note says how to add one. The Tatar "Say it here" lines now
have ▶ Listen buttons (106 of 112 already recorded).

**Look:** warm paper background, a header band in each palace's colours (Bashkir green → blue,
Tatar red → green) with a gold stripe, pill buttons, big word cards, and a Verb Lab chart whose
first column and top row stay put when you scroll. CSS only (`explorer/style.css`), no fonts or
images to download.

**Verb Lab · 📇 Worksheet (the default view):** three equal columns of verb cards across a desktop screen (two on a narrow window, one on a phone; the browser app uses most of the screen width on desktop), laid out like your Master Conjugation Worksheet:
one card per verb (back-vowel verbs green, front gold, compounds plum), tense tabs on each card,
\+ affirmative / − negative columns, category chips, search, 👁 Practice (every form hidden until you
tap it) and 🖨 Print (all tenses, controls hidden). Compound verbs show the frozen part grey and the
changing verb in colour. The forms come from the one verb engine, not the worksheet's own rules.

**Grammar tab (Tatar):** 🧭 cases (a case wheel for any noun you type, with a
Russian-loanword switch; in / from / to tables and a quiz; engine `tools/tatar_cases.py` =
`explorer/cases.js`), ✍️ the
Studio's case sentences (fill the gap, with the reason), 👤 pronoun cases, 📅 days of
the week with the Bashkir bridge, 🔢 numbers, 📈 more / most, 🔗 linking words, 🧱 sentences
(the worksheet's two-chunk trainer: build-up ➜ verb, object highlighted; the quiz also asks
for the same sentence with another person, answered by the verb engine; a test checks every
verb chunk against the engine; names and places made generic for this public repo). All from
your own notes in `app/data/tatar/guide.json` (hand-kept: edit there).

**Map tab (both palaces) and the Streamlit maps:** an offline map like Diwa ng Tahanan's Mapa:
local Leaflet 1.9.4 (`explorer/vendor/leaflet/`) and Natural Earth outlines (public domain) of
Bashkortostan, Tatarstan, their neighbours, the Volga, Kama, Agidel and other rivers and the
reservoirs, in `explorer/map/volga-map.js` (made by `tools/build_map.py` from the downloaded
Natural Earth files; see its header). No web tiles, so it works behind a VPN. Dots: the
Geography room's Bashkir cities and landmarks, and Tatarstan towns in
`app/data/tatar/places.json` (coordinates from Natural Earth populated places). The Streamlit
Geography room (Bashkort Mind) and the new 🗺️ Tatarstan map room (Tatar Mind) show the same map
(`build_explorer.map_page`); the old online `st.map` is gone. `tests/test_map.py` checks every
dot lies inside its own republic and that no page asks for web tiles.

It is built from `explorer/` by
`tools/build_explorer.py` (`--check` in health); `explorer/index.html` is the
same page split into files for editing. The same room offers an **Anki deck**
(`tools/build_anki.py`: every word with its clip, both directions, stable ids
so a newer deck updates your cards)) and a **printable PDF** (`tools/build_pdf.py`: every word with beats,
meaning, a "▶ listen" link and a QR code that plays its clip from GitHub in the
browser; embedded PDF audio would only play in Acrobat, so it links instead;
font DejaVu Sans in `tools/fonts/` covers every Bashkir and Tatar letter).

## Сәлам course (Tatar Mind)

The room "📗 Сәлам course" follows the order of the Сәлам school course
(Tatarstan's Institute for Educational Development, [selam.tatar](https://selam.tatar/)),
one module at a time: word cards with beats and the Tatar voice, "Say it in a
sentence" lines, a short grammar note per lesson, and three quizzes (What do
you say? for a moment in the day, a meaning quiz, and Кем or Нәрсә?). The data
is hand-kept in `app/data/tatar/selam.json` (`tests/test_selam.py` checks it).
It holds **our own** word lists, sentences and situations only: the book's
text, pictures and audio stay out of this public repo, and its own audio is on
its site. Words marked unsure (the two blues, күк and зәңгәр) need a native
speaker's check. Modules so far: 1 (10 lessons) and 2 (7 lessons).

## Start it on Windows (double-click)

**BashTat.bat is the one app now.** It starts a small server on this computer only
(`tools/serve.py`, standard library) and opens http://localhost:8600/explorer/index.html.
It is the browser app laid out like the Streamlit app: a sidebar with the palace
(🦅 Bashkort, 🕌 Tatar, 🌹 Turkish Mind), the rooms under **Navigate**, 📊 Progress
(stations lit) and 🎯 Today (words to review), and the room on the right under a big
title. Because it is served from the repo folder, every clip and every picture you
painted (`palaces/<palace>/pictures/`) shows, with no internet. On a phone-sized window
the sidebar folds behind ☰. Rooms: Palace, Audio Dictionary, Example
Sentences, Review, Verb Lab and Grammar (Tatar), Geography (Bashkir, Tatar), 🦅 Perches (small places, seven zoom rooms), 📍 Pook
places (every small place, all wings), 🕊️ Peace Gate (all three Minds: тынычлык, тыныслыҡ, barış and
Tagalog kapayapaan, each with its root, ending, a sentence, recordings and two sources;
data in `app/data/shared/peace_gate.json`), 🕸️ Net Explorer (`web/net.html` inside the page;
the offline zip carries it), 📺 TV & World TV and 📻 Radio & podcasts (what
`find_media.py` found and checked on the PC, played right in the page), 🔤 Alphabet
(Bashkir: 42 letters, the 9 special ones with sound and example), 📇 Verb Sheet and
🎶 Şiir ve Şarkı (Turkish: 46 verb cards, a tab per tense, three columns on a desktop;
songs without lyrics), 📥 Study files, and the Bashkort Mind's ✨ Golden Light (the
legacy proverb and the 10 Ural-Batyr stations), ⚖️ Independence (the twelve reasons)
and 📚 Four Birds (birds, quiz, Kierkegaard and Wittgenstein; its data now lives in
`app/data/bashkir/four_birds.json`, read by both apps), ⚔️ Ural-Batyr Epic (10 chapters:
story, memory palace, vocabulary, unveiling), 📖 Cultural Context (browse by word,
by OCM code or by theme) and 🌟 Truth Unveiled (proverbs, timeline, cultural facts and the
duality); in every Mind 🧘 Sacred Practice (breathing and silence timers, a logismoi log,
self-acting progress) and 📈 Your Journey (Kierkegaard's three stages from your review cards,
lanterns and days, a reflection journal and milestones, all kept in this browser), plus the
Bashkort Mind's 📚 The Eleven Pillars (the seven layers and the works). Their lists live in
`app/data/shared/practice.json`, read by both apps. The Tatar Mind also has 📗 Сәлам course
(modules and lessons, word cards with beats, and the What do you say? / meaning / Кем or Нәрсә?
quizzes) and 🎓 Lectures & Books (the Tatar Vault's media notes). The Bashkort Mind's
✍️ Sentence Builder has the patterns, a word bank sorted like Streamlit's (part of speech,
then OCM code, then keywords), tap-to-remove words, 🔊 the sentence in the recorded voice
word by word, ⬇️ an MP3 made by joining the word clips (open with BashTat.bat), and a
phrasebook. ⚙️ Settings (every Mind) sets the browser voice speed, saves or loads all your
progress as one JSON file, resets it (tap twice), and shows your stage and the About text.
Its 🖼️ **Pictures** part finds any painted picture (type "Blue Mosque"): tap a kept version
to show it first everywhere (with BashTat.bat open it is copied to `<id>.jpg` and
`index.json` "shown"), or tick 🎨 Repaint with a note ("six minarets, blue tiles inside").
The list is saved to `palaces/repaint.json` (on this PC only), and `paint_all.bat` paints
those first, adds your note to the prompt, keeps every old version, then drops them from the list.

| File | What it does |
|------|--------------|
| `BashTat.bat` | **The one app** in your browser at http://localhost:8600 (all four palaces, clips and paintings, offline). Keep its window open while you study |
| `run_app.bat` / `run_app.ps1` | Starts the app (both palaces) at http://localhost:8501; installs `requirements.txt` the first time |
| `open_browser_app.bat` | Opens `web/bashtat.html`, the one-file browser app (no Python needed) |
| `run_captions.bat` | Live captions: pick a browser tab, VB-Cable, the microphone or a YouTube link, then the language (ba, tt, ru, tl, tr) |
| `record_audio.bat` | Records every Bashkir and Tatar text that has no clip yet, offline, and carries on where it stopped (see Audio gaps below) |
| `stop_recording.bat` | Pauses `record_audio.bat` at its next save point |
| `push_recordings.bat` | Puts the clips you recorded on GitHub: shows how many are new, asks, then pushes them as a new `recordings-<date>` branch (never `main`) and opens the pull-request page. Your folder is not changed |
| `fix_letters.bat` | Fixes how the offline voices say ң (Tatar, Bashkir) and ҙ (Bashkir): a 10-minute listen test, your pick per letter, then an offline re-record of every clip with that letter (stop/resume safe). See "Fixing ң and ҙ" below |
| `find_media.bat` | Searches open radio, podcast and TV directories (radio-browser.info, Apple Podcasts search, iptv-org) in Tatar, Bashkir and Turkish words, keeps only what plays from your PC, and writes `app/data/world/media_found.json` (room 📻 Radio & podcasts) and `playlists/found_<lang>.m3u` (World TV, VLC) |
| `paint.bat` | The paint app (http://127.0.0.1:8766): a picture for every station and pook room of the three Minds (`app/data/paint/prompts.json`, 585 prompts: every station and every Perch room. Each prompt names the place and its land (Bashkortostan, Tatarstan, Türkiye) and the room's scene; landmark stations use a hand-written scene from `app/data/paint/station_scenes.json`, so the Blue Mosque is painted as a mosque with six minarets, not as its colour words; prompts are cut at about 55 words so the offline painter reads all of it). Paint on the PC (SD-Turbo, offline) or online (FLUX.1-schnell on your free Hugging Face minutes); edit the prompt, 🔁 for another try; choose 4 steps to watch the picture improve step by step. Every paint is kept (`<id>.v1.jpg`, `.v2.jpg`, …); click a small picture to choose which one the palace shows, and 🔁 in the walk rotates through them all (🎨 Repaint in the walk opens the paint app at that picture). Pictures go to `palaces/<palace>/pictures/` and show at each station and pook room when you walk a palace (Streamlit and the browser page) |
| `paint_all.bat` | Paints every missing picture of all three Minds offline (SD-Turbo on the PC), in a window that shows "N of 432 done, about X left". Never overwrites a picture you made. A live gallery opens in your browser (`palaces/painting_now.html`, reloads every 5 s): the picture being painted with its prompt, then every finished one, newest first. `stop_painting.bat` pauses it after the current picture; run it again to carry on. Commit `palaces/*/pictures/` to put them on GitHub |
| `import_words.bat` | **Word inbox.** Collect words anywhere, even offline, then bring them in. Type rows into `inbox/bashkir.tsv`, `inbox/tatar.tsv` or `inbox/turkish.tsv` (Excel or Notepad, TAB between columns: word, english, place, room, sentence, sentence_english, source; only word and english are needed), or use the app's **➕ Add word** room: on BashTat.bat it writes straight into the inbox; opened as a file it keeps the words and downloads `bashtat-inbox-<palace>-<date>.tsv`, which the import picks up from Downloads. `tools/import_words.py` skips words the palace already has, finds twins in the other Minds (Apertium twin list, or the same English meaning), adds the rest to `app/data/<palace>/my_words.json` (kept apart from `lexicon.json`, which `import_open.py` rebuilds), archives the rows in `inbox/done/`, and leaves rows that need fixing in the inbox. Your words then show in the Dictionary (✍️ yours), Example Sentences, the ➕ Add word room, and `audio_gaps.py` area "my words", so `record_audio.bat` records them next. `--dry-run` shows what would happen. This repo is public: whatever you write in the word, sentence and source columns goes public once committed, so keep private notes out |
| `hunt.bat` | **📚 Text hunt.** Bring in books and texts you find. In the app's 📚 Text hunt room, choose a `.txt` or `.md` file (or paste text): it cuts it into sentences, says how many words your dictionary knows, finds inside their endings, or doesn't know yet, and lists the new words with ➕ inbox buttons. Choose whether it can be shared: **🌍 open** (public domain, CC, your own writing; give the source and licence) is kept in `corpus/open/<palace>/` and goes to GitHub; **🔒 private** (a book you own) is kept in `corpus/private/<palace>/`, which is git-ignored, and its sentences show only on BashTat.bat. Then double-click `hunt.bat`: it cuts every text into sentences (`tools/corpus.py build` → `app/data/<palace>/texts.json`, and `texts_private.json` on this PC), imports the word inbox, records the sentences offline (area "my texts" of `audio_gaps.py`; Bashkir and Tatar, Turkish has no text recorder yet), rebuilds the app, and runs `push_recordings.py`, which now also brings open texts, their sentences, your words and the inbox files, and never a private text or its clips. Offline, the commit waits on this PC as a branch; run it again when you're online. The words your texts use that the dictionary lacks are in `hunt/<palace>-unknown.tsv`, most frequent first: write their English in the inbox and run `import_words.bat`. Saving texts needs BashTat.bat (localhost); `record_audio.bat` option 1 skips "my texts", so it never records a whole book by surprise. **▶ buttons:** on BashTat.bat the Text hunt, ➕ Add word and ⚙️ Settings rooms have ▶ buttons (Process my texts, Import my words, Record missing audio, Paint missing pictures, Push to GitHub, Pause). Each starts that .bat in its own titled window (POST `/run` in `tools/serve.py`, which starts only the helpers listed in `JOBS`), so you never leave the page; when the window finishes, press F5 to see the result. **Safety:** `serve.py` answers saves, ▶ jobs and private texts only for its own page (Host must be localhost/127.0.0.1 on its port, any Origin must match, saves must be JSON), so another website open in the browser can't use it; every file read checks the Host too, and private files (`corpus/private`, `texts_private.json`, `hunt/`, `.git`) are never served as files; ▶ Process my texts and ▶ Push to GitHub ask before anything goes public |
| `tools/forms.py` | **Find a word inside its endings.** Type *китапларны*, *укыйм*, *йылда* or *gidiyorum* in 🔊 Audio Dictionary: when the exact word isn't there, the app shows the dictionary word inside it with its endings (*китап* "book" + plural + object). The common endings and irregular forms (*миңа* = *мин* "to me") of all three languages are in `app/data/shared/endings.json`; the rule tries every reading up to three endings deep and keeps the one with the fewest endings, then the longest stem; verb stems are matched to their dictionary form (*укы-* → *уку*, *урынлаш-* → *урынлашыу*, *git* from *gid-*). It is a guess, marked as one. `python tools/forms.py --coverage` measures it on the example sentences: it finds about 4,800 Tatar, 3,000 Bashkir and 6,100 Turkish word forms that the dictionary misses as written. Names (*Том*) and words the dictionary lacks (*кирәк*) stay unfound: add those through the word inbox |
| `make_shortcuts.ps1` | Run once: puts "BashTat app", "BashTat browser", "BashTat captions", "BashTat record audio", "BashTat stop recording" and "BashTat push recordings" shortcuts on the Desktop (plus "Gul build (Turkish)") |

## Layout

| Folder | What it holds |
|--------|---------------|
| `palaces/bashkir/` | Bashkir palace: app from Bashkort_Dictionary, MMS-bak clips, voice tools from Basqort, later a Bashkir vault |
| `palaces/tatar/` | Tatar palace: the Obsidian "Tatar Vault", `tools/vault.py`, the Nested Hearth page |
| `net/` | BashTat Net: one offline graph over all four palaces (`bashtat_net.json`, Cypher copy, hand-kept `roots.json` and `station_ocm.json`); viewer in `web/net.html` |
| `app/` | **The BashTat app** (grown from the Bashkir enhanced app): `app.py`, `modules/`, `data/bashkir/`, `data/tatar/` (generated) |
| `streamlit_app.py` | Starts `app/app.py`; the same file locally and on Streamlit Cloud |
| `explorer/` | The light offline page (`index.html`, `app.js`, `style.css`, generated `data.js`) |
| `tools/` | Repo-wide scripts: `check.py` (health check), `import_palace.py` (copy a palace in and record its source), `build_explorer.py` (both palaces → `explorer/data.js`), `build_tatar_mind.py` (Tatar Vault data → `app/data/tatar/`) |
| `tests/` | Tests for the repo-wide scripts |
| `palaces.json` | The manifest: which palaces exist, where they come from, whether they are imported |

## Public repo

This repo is public so Streamlit Community Cloud can run the app from it. Personal notes, private people and copyrighted book text stay out.

## Checks (required before merging)

Every push and pull request runs two GitHub checks, the same pattern as Diwa ng Tahanan:

- **health** (`.github/workflows/health.yml`): `tools/check.py` invariants, the Tatar app matches its vault, the Explorer and Tatar Mind data match their palaces, Python and JavaScript compile. It posts a short report on the pull request.
- **tests** (`.github/workflows/tests.yml`): unit tests for the repo tools, beats, Tatar Mind data, every app room in both palaces, the Tatar vault round trip, and the Bashkir voice maker and clips.

`main` should require both (Settings → Branches, see docs/PLAN.md). To run them on your own machine:

```
python tools/check.py
python -m unittest discover -s tests -v
```

Both need only Python 3, no packages.

## Tatar palace: how to use it

Open `palaces/tatar/Tatar Vault` in Obsidian (start at **00 Учак**), and open `palaces/tatar/index.html` in a browser for the app. After editing notes:

```
cd palaces/tatar
python tools/vault.py build    # vault -> tatar_db.json -> index.html
python tools/vault.py check    # app matches the vault? (CI runs this)
```

Details are in [palaces/tatar/README.md](palaces/tatar/README.md).

## Bashkir palace: how to use it

```
cd palaces/bashkir/app
pip install streamlit gTTS deep-translator pandas requests
streamlit run app.py
```

It plays the 1,475 MMS-bak clips where they exist. Details: [palaces/bashkir/README.md](palaces/bashkir/README.md).

## Live subtitles (beside VLC)

`tools/live_subs/` captions Bashkir, Tatar and Russian speech live while you
watch a channel, labelling each stretch BA / TT / RU so code-switching shows,
with the English in grey under each line (offline NLLB-200). Tagalog and
Turkish have a one-language mode (`--lang tl` / `--lang tr`). Captions are
saved per language in `Desktop/BashTat Captions/` (Bashkir, Tatar, Russian,
Tagalog, Turkish).
Offline on the laptop CPU (GigaAM Bashkir + Russian models, text language-ID,
the Kazakh→Bashkir corrector from the Turkic transcription repo as fallback).
Turkish shows in a browser tab: double-click `turkish_captions.bat` (shortcut "BashTat Turkish captions"), press Share a tab, pick the show. See [tools/live_subs/README.md](tools/live_subs/README.md).

## World TV and playlists

`playlists/*.m3u` hold the channel lists you sent (Russia and Turkic regions,
Cyprus, Romania, Moldova, Czech Republic, Egypt), each with only the matching
epgshare01 guide files. They open straight in VLC, and the live-subtitle tool
reads them (`--playlist playlists/russia-turkic.m3u --pick 1`).
`tools/build_channels.py` turns them into the cards of the **🌍 World TV**
room (both palaces); `--check` runs in the health check. On the laptop,
`python tools/check_streams.py` tries each stream for one second of sound and
saves `playlists/stream_status.json`; rebuild the cards to show the result.
A failure means "did not play from this laptop that day" (geo-blocks, VPN,
headers), not "dead".

## Tatar voice clips

`tools/tatar_voice/make_audio_tat.py` records every Tatar text in Tatar Mind (957 words, verbs, lines, drills) with Meta's MMS Tatar voice, swapping ө ң җ һ to the letters that voice knows (μ њ ђ ћ). It runs on the PC in chunks of 500, pushes each chunk to the project branch (never `main`) with `--push`, pauses at a `STOP` file in `palaces/tatar/audio_tat/`, and stops after 3 hours. Two rules from you are built in: **Russian voice** (facebook/mms-tts-rus, the received pronunciation) for single letters, Russian loanwords listed in `tools/tatar_voice/russian_voice.txt` (edit it by ear) and texts with ц щ ё ъ; and **crisp endings**: a single word is spoken in beats (рәх-мәт), each line closes with a stop, and every clip gets 0.3 s of silence after it, because MMS voices tend to swallow the last sound. `--no-crisp` and `--no-russian` turn them off for comparison. Clips land in `palaces/tatar/audio_tat/`; the app and the offline page play them as soon as they exist. Check the hard letters by ear on `palaces/tatar/audio_tat/letters.html`. Since 14 December 2026 it also records the **Grammar guide's Tatar strings** (Bashkir bridge notes, English and suffix patterns left out; the guide's Russian loans get the Russian voice) and the **Worksheet verb forms**: present, past and future, yes and no, all six persons, for the first 60 Worksheet verbs (`--verbs N`, `--verbs 0` for none). The clip text is made by the same verb engine as the Worksheet, so every 🔊 there finds its clip.

```
py tools/tatar_voice/make_audio_tat.py --limit 20          # a small batch to judge first
py tools/tatar_voice/make_audio_tat.py --chunk 500 --push  # the full run
```

## Bringing a palace in again

```
python tools/import_palace.py tatar /path/to/tatar-memory-palace
python tools/import_palace.py bashkir /path/to/Bashkort_Dictionary /path/to/Basqort
```

It copies the tracked files (never caches), writes `PROVENANCE.json` with the source commit and an md5 per file, and gives the same result when run twice. Careful: it overwrites files in the palace folder, so edit the vault here OR in the old repo, not both.

## Where things come from

- [Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary) (Bashkir app)
- [Basqort](https://github.com/MasonMorr19/Basqort) (new Bashkir edits)
- [tatar-memory-palace](https://github.com/MasonMorr19/tatar-memory-palace) (Tatar vault and app)

The originals keep working. Each import records the source commit in `PROVENANCE.json`.

## 📖 Dictionary and open sources

The browser app has a **📖 Dictionary** tab in every palace. **Example sentences come 75 a page** (browser and Streamlit): ⏮ first, ‹ back, a page box to type any page, next ›, ⏭ last and 🎲 a random page; in the browser the ← → keys flip pages too, and "💬 Jump to the sentences" skips the dictionary list. A search shows your palace words first, then open dictionary entries and example sentences, each with its source, and a 🔊 that plays the recording when there is one. The entries come from `app/data/<palace>/lexicon.json` and `examples.json`, made on the laptop by `tools/import_open.py` from sources whose licences allow a public repo:

| Source | What | Licence |
|---|---|---|
| Google SMOL / GATITOS | about 4,000 English to Bashkir words and phrases | CC BY 4.0 |
| Wiktionary via kaikki.org | Bashkir and Tatar entries with part of speech | CC BY-SA 4.0 |
| Tatoeba | Bashkir and Tatar sentences with English translations (each links back) | CC BY 2.0 FR |
| FLORES+ (gated: accept its terms on Hugging Face once) | 1,635 Bashkir and 1,643 Tatar sentences (dev + devtest), the same line in Bashkir, Tatar and English; each shows its twin. Peace first: news lines about killing, bombs or war are left out (`calm()` in the import) | CC BY-SA 4.0 |

Download them into a folder outside the repo (`open_data/smol/en_ba.jsonl`, `open_data/kaikki/{bashkir,tatar}.jsonl`, `open_data/tatoeba/{bak,tat,eng}_sentences.tsv` + `links.csv`, `open_data/flores/{dev,devtest}/{bak_Cyrl,tat_Cyrl,eng_Latn}.jsonl`), then run `python tools/import_open.py --src ..\open_data`. A missing file is skipped. Copyrighted corpora (news collections, books, dictionaries) are never imported: they stay on the laptop. Meanings from open sources are not yet checked by a teacher, and the page says so.

## Bashkir clips with your voice rules

`tools/bashkir_voice/rerecord_bak.py` re-records the 1,475 Bashkir palace clips with the two rules the Tatar clips already follow: **crisp endings** (a single word in beats, ба-тыр, plus 0.3 s of silence so the last sound is heard) and the **Russian voice** for single letters, the loans in `tools/bashkir_voice/russian_voice.txt` and texts with ц щ ё ъ. Same texts and file names as before, so every page plays the new clips at once. It runs on the laptop in chunks of 250, skips clips already marked `"crisp": true`, and pauses at a `STOP` file in `palaces/bashkir/app/audio_bak/`.

## 🔇 Audio gaps: what still has no clip

`tools/audio_gaps.py` lists every Bashkir and Tatar text the apps can play (browser page and Streamlit) that has no recorded clip yet, area by area: the palace walk (station words, lines, pook places), the Streamlit rooms (words, Сәлам, expressions, Verb Lab), the Verb Lab chart (every infinitive and every form: 7 tenses, yes and no, all persons, 157 verbs), the Grammar guide, and, as optional areas, the open Dictionary and example sentences. It uses the same key as the apps (md5 of the tidied text), so a text it calls recorded really plays. Table on 14 December 2026, before the gap run:

Turkish has its own recorder, `tools/turkish_voice/make_audio_tr.py --list`. Since 2026-12-23 it also reads the example sentences
quoted in the Perch rooms (81 clips), except lines with digits: the offline voice skips numbers, so those keep the browser's voice.

| Palace | Area | Texts | Recorded | Missing |
|---|---|---|---|---|
| bashkir | palace walk | 307 | 283 | 24 |
| bashkir | streamlit rooms | 296 | 296 | 0 |
| bashkir | dictionary (optional) | 6,152 | 424 | 5,728 |
| bashkir | sentences (optional) | 1,721 | 1 | 1,720 |
| tatar | palace walk | 401 | 320 | 81 |
| tatar | streamlit rooms | 1,039 | 921 | 118 |
| tatar | verbs | 12,080 | 2,691 | 9,389 |
| tatar | grammar | 1,237 | 1,237 | 0 |
| tatar | dictionary (optional) | 3,747 | 420 | 3,327 |
| tatar | sentences (optional) | 8,463 | 20 | 8,443 |

Both recorders fill the gaps with `--gaps` (the default areas; name areas to add the big ones):

```
python tools/tatar_voice/make_audio_tat.py --gaps --chunk 500
python tools/bashkir_voice/rerecord_bak.py --gaps
python tools/tatar_voice/make_audio_tat.py --gaps dictionary sentences   # later: about 11,800 more
```

**Record them yourself, offline:** double-click **`record_audio.bat`** (or the Desktop shortcut "BashTat record audio" after running `make_shortcuts.ps1` again). It shows what is missing, asks 1 (the gaps, about 4 hours) or 2 (the Dictionary and sentences too, overnight), and uses only the voices already on the PC (`HF_HUB_OFFLINE=1`). To stop at a good point, double-click **`stop_recording.bat`**: it pauses at the next save, every 100 clips (1-3 minutes). Closing the window is safe too: a clip is only counted once both the mp3 and its line in `index.json` exist, so anything half-done is made again next time. At the end it rebuilds the browser page so the new clips play there, and shows the table again. To put the clips on GitHub, double-click **`push_recordings.bat`** ("BashTat push recordings"): it fetches main, copies only the clips main does not have yet into a fresh copy (merging the two `index.json` files), rebuilds the browser page, runs the checks, pushes a new `recordings-<date>-<time>` branch and opens GitHub's "create pull request" page. Or type "push" in the BashTat thread.

### Fixing ң and ҙ

The Meta MMS voices often blur **ң** (the "ng" of *sing*) and **ҙ** (the "th" of *this*); the fine-tuned Tatar voice's model card says a native speaker rarely heard the right sound from MMS. Recording the same text again with the same voice gives the same clip, so **`fix_letters.bat`** ("BashTat fix letters") tries real fixes and lets your ear choose:

| Letter | Fixes to compare |
|---|---|
| Tatar ң (5,603 clips) | `now` (keep) · `fine` (fine-tuned voice [Kiraminev/mms-tts-tat-tatartts-120m](https://huggingface.co/Kiraminev/mms-tts-tat-tatartts-120m), CC BY-NC 4.0, a one-time 145 MB download) · `ng` (spelled нг) · `slow` (25% slower) |
| Bashkir ң (1,511) | `now` · `ng` · `slow` |
| Bashkir ҙ (2,269) | `now` · `z` (spelled з) · `slow` |

Choose 1: it makes about 80 test clips and opens `palaces/letter_test/index.html` (local only), one row per word and one column per fix; then you type your pick for each letter, and it re-records every clip with that letter (about 8,400 clips, 6-8 hours offline, single words first). Stop with `stop_recording.bat`; choose 2 later to carry on (a clip whose `index.json` entry already has the same `"fix"` is skipped). Then `push_recordings.bat` puts the changed clips on GitHub. Engine: `tools/letter_fix.py` (`count | download | test | choose | record`).

Until a clip exists, 🔊 falls back to the browser's Russian voice.

## BashTat Net: one graph for every Mind

`python3 tools/build_net.py` turns the four palaces into one offline graph: `net/bashtat_net.json` (the master), `net/bashtat_net.cypher` (the same graph for Neo4j, optional) and `web/net.html` (a one-file viewer that needs no internet). It is about 3,200 nodes and 5,900 links:

- every palace word, with its station and locus;
- every **Perch** (🦅 small place) with its locus, and the words of its seven zoom rooms (edge `perch`, with the room), plus the words you added through the word inbox (`my_words.json`, marked `mine`, with their twins). This lifts the palace words to Bashkir 261, Tatar 511, Turkish 623;
- Tatar–Bashkir and Turkish–Tatar **twins** from Apertium, always `verified: false`;
- **OCM themes**, the shared floor. Bashkir 178/261 words have themes from the palace. Tatar 232/511 and Turkish 612/623 inherit them from a twin, the same English gloss or their station (`net/station_ocm.json`), and each link says which. The 257 Tatar words that sit at no station wait for the LaBSE sorter;
- the BashkortNet relations (ISA, HAS_PART …);
- **roots** shared across the Minds, hand-kept with sources in `net/roots.json`. The first is **S-L-M** (peace): *сәлам*, *сәләм*, *selam*, *selamet* and Tagalog *salamat*, with Malay *selam* ("dive") recorded as a false twin.

In the app it sits at the top of **🕸️ BashkortNet / TatarNet / TürkNet Explorer**, with downloads for all three files. CI checks that the files match the palaces (`--check`), and `tests/test_net.py` checks the graph has no broken links, every twin is unverified and every inherited theme says where it came from. See `net/README.md`.

## BashTat Net: Tatar and Bashkir twins

`app/data/net/twins.json` holds about 26,000 Tatar–Bashkir word pairs from the Apertium Tatar–Bashkir dictionary (GPL-3.0, [apertium-tat-bak](https://github.com/apertium/apertium-tat-bak)), made by `python tools/build_twins.py --dix apertium-tat-bak.tat-bak.dix`. Names and abbreviations are left out. The 📖 Dictionary uses them to even out the two palaces: a word that has no English meaning in its own palace borrows the meaning of its twin, shown with a dashed "via Bashkir twin …" chip and never over a real entry. That adds about 2,400 Tatar and 470 Bashkir entries. Twins come from machine-translation data, so they are likely equivalents, not checked ones.

## 🖼️ Seven pictures at every station

Stations get the same seven zoom rooms as Perches (🦅 eagle … 🔭 lookout), one picture each, and each picture
carries **two of the station's own words**, so seven pictures teach 14 words. They live in
`app/data/<palace>/station_rooms.json` (two words + a short scene for the painter per room) and show under
**Seven pictures** at the top of a station. `python tools/station_rooms.py` checks them (CI, `tests/test_station_rooms.py`)
and `--gaps` lists stations still to do. Pictures: `palaces/<palace>/pictures/<palace>-<station id>-<room>.jpg`.
Done: all 8 Bashkort stations (56 pictures) and all 54 Tatar stations (378 pictures). For Tatar, 255 open words were added first
so every stop has at least 14: Wiktionary (kaikki) nouns and adjectives whose gloss matches the gloss of their Bashkir twin
(Apertium tat-bak), written as Tatar Vault noun notes and placed in the station's `vocab` (or `tools/tatar_study_stations.json`).
All of them were already recorded. For Turkish, 244 open words were added (all 61 stations now 14): Wiktionary (kaikki)
nouns and adjectives whose gloss matches an English translation listed with them in ru.wiktionary's translation tables
(two independent dictionaries), written as Türkiye Vault word notes and recorded with the offline Turkish voice; 427 pictures.

## 🦅 Perches: places within a locus (seven zoom rooms)

Small places are now **Perches**, where the eagle lands: any real place inside a locus, not only
towns (an arena, a university, a restaurant). Inside, you zoom in: 🦅 **Eagle's eye** → 🚪 **Gate**
→ 🛤️ **Path** → ❤️ **Heart** → ✋ **Close-up** → 👂 **Listen** → 🔭 **Lookout**, which ends on тыныслыҡ / тынычлык.
👂 **Listen** (added 2026-12-22, VI · To Understand; Close-up is now V · To Reason) is the sounds of the place: the drip in
Shulgan-Tash, the ney in Konya, backgammon dice in the coffeehouse. So every place has seven pictures and at least
14 words (two a picture is the floor; Perches have three).
Each room follows Diwa ng Tahanan's stairs (I To Be … VII To Intend) and has a scene to picture
(👁️ what you see, 🗿 who is there, 🎬 what they do: the painter paints exactly this), 3–4 words
with glosses and sources, a pattern sentence and the best real Tatoeba/FLORES+ sentence with
its link. The recipe is in [docs/perch-recipe.md](docs/perch-recipe.md); `tools/build_perches.py`
fills in glosses and sentences (CI `--check`, `tests/test_perches.py`). First full Perches: the
**Ufa Arena** (Salavat Yulaev's ice) and **Bashkir State University** (Bashkort Mind) and
**Tubatay**, Kazan's Tatar fast food with its prayer room (Tatar Mind). Since then every Bashkir
(14) and Tatar (10) place is a full Perch: 144 rooms, each with a scene and 3–4 words. The old
one-word line of each Gate / Heart / Lookout stays as its second sentence (it is recorded).
The 31 Turkish places are full Perches too (186 rooms). Write their rooms in the Türkiye Vault's
`pook/` notes (Properties: `zoom`, `words`, `imago`, `statue`, `action`); `tools/turkish_vault.py build`
runs the same Perch builder, and `Türkiye Vault/_data/gloss.md` picks the right sense of a word
(ateş 'fire', not the name). The browser room and the
Streamlit page are both called **🦅 Perches**.

Three Bashkir Perches from the Ufa vlog scan (2026-12-23): **Gostiny Dvor**, Ufa's old arcaded merchants' hall
(built 1825 to the 1860s, reopened 1999); **Һабантуй**, the Bashkir plough feast with көрәш wrestling, horse
races and the egg-and-spoon race; and **Умарталыҡ**, a Bashkir apiary and honey house (hives at a linden forest,
honeycomb, tea with honey). 21 rooms, 63 words that the open dictionaries already have, 23 new lines recorded
with the offline Bashkir voice, 21 pictures. Facts with only one source are marked `unsure`.
Two more the same day: **the World Folkloriada** (Ufa hosted the 6th CIOFF World Folkloriada in July 2021:
folk dancers of many lands, ending in one big circle of peace) and **the Zilim river** (boats from the
Imendyashevo camp near Tash-Asty, the white cliff, a starry night by the fire), 14 rooms, 16 new lines.

**New Bashkort stations: the upper Ağiҙel (2026-12-23).** The first three of the owner's 26 picks: **Сермән**
(Sermenevo, a hollow stem learns to sing), **Иҫке Собханғол** (Starosubkhangulovo, a climb to a wild-bee tree) and
**Нөгөш** (Nugush, an August day by the lake). Each has 14 words new to the palace, two in each of its seven pictures, and the
walk ends on тыныслыҡ (peace). They live in `tools/bashkir_new_stations.json`, not in the imported palace;
`tools/build_bashkir_mind.py` adds them and stops if a word is missing from the cross-checked word bank, is already in the
palace, or a place has fewer than two sources. The walks are imagined; the place facts are kept to what the listed
sources say. No native speaker has checked the words yet. To add the next station: edit that file, `station_rooms.json`
and `station_scenes.json`, then run `build_bashkir_mind.py`, `paint/make_prompts.py`, `paint/paint_all.py` and `build_explorer.py`.

### Older notes: pook

Like the barangay and nayon of Diwa ng Tahanan, a **pook** is a small real place inside a locus, with three rooms: **Инеү** (entrance), **Үҙәк** (centre) and **Күренеш** (view). Each room holds one palace word and a short line, "Бында … бар." (There is … here), with 🔊. The Bashkir palace starts with 8 pook: the Salawat Yulayev Monument (Ufa), Toratau and Yuraktau (Three Shikhans), the Shulgan-Tash cave and the wild-hive forest of the Burzyan bee, the Yamantau summit and the South Ural reserve, and Iremel (Beloretsk). They are hand-kept in `app/data/bashkir/pook.json`. Facts are short, in our own words, with sources linked. Coordinates are added only where a source gives them, and those places appear as gold dots on the Map. `unsure` marks what a speaker should check. The Tatar palace has 5 pook (rooms **Керү**, **Үзәк**, **Күренеш**; line "Монда … бар."): the Kazan Kremlin and the Old Tatar Quarter under Landmarks, and Bolgar, Sviyazhsk (Зөя) and the Yelabuga hillfort under Cities & water (`app/data/tatar/pook.json`). Where a place has a history of conquest, its last room ends on a peace word. Open a wing in the browser app to see its pook.

