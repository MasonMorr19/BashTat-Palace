# Turkish Mind (Türkçe), codename Gül (rose) — the third BashTat palace

Turkish joins Bashkort Mind and Tatar Mind in the same app. Pick **🌹 Turkish Mind (Gül)** in the sidebar.

## The walk

Thirteen loci, 61 stations, 610 words. Each station has an opening and a closing line. The walk goes round
Türkiye, crosses the Black Sea to Kazan (Tatar Mind) and comes home to **Sinop, the harbour of peace**, where it
ends on the word *gül* (rose).

| # | Locus | Stations | What you learn there |
|---|---|---|---|
| 1 | İstanbul 🌉 | 1–6 | greetings, numbers 1–10, the bazaar, the ferry, colours, question words |
| 2 | Kocaeli (İzmit) 🏗️ | 7–8 | work and travel; the 1999 earthquake: help, neighbours, solidarity, *geçmiş olsun* |
| 3 | Düzce 🏛️ | 9–10 | Konuralp's Roman past; town words of a province rebuilt after 1999 |
| 4 | Bursa 🧵 | 11–16 | the body, clothes, nature, weather, animals, food |
| 5 | Troy 🐴 | 17–18 | story words (legend, hero, poet), the past and the future; *savaş* is always followed by *ateşkes* |
| 6 | İzmir 🕰️ | 19–21 | telling the time, the Kordon seaside, Kemeraltı market |
| 7 | Konya 🌀 | 22–27 | peace words (barış, huzur, dostluk…), feelings, verbs, joining words |
| 8 | Ankara 🏠 | 28–33 | family, the home, days, seasons, school and work, I/you/this |
| 9 | Batman 🏞️ | 34–35 | Hasankeyf on the Tigris: water, change, memory; a land of many languages and guests |
| 10 | Ağrı Dağı 🏔️ | 36–37 | one mountain, many names; the song station (İbrahim Tatlıses, "Ağrı Dağı") |
| 11 | Trabzon 🌲 | 38–39 | highland pasture, fog, hazelnuts, the horon; the quiet of Sümela |
| 12 | Kazan 🌉 | 40–41 | across the sea to Tatar Mind: words with Tatar twins, numbers 20–1000 |
| 13 | **Sinop 🕊️ (special)** | 42–44 | Diogenes' simple life, the lighthouse and the four directions, the closing vows of peace, *gül* |

Pook (`app/data/turkish/pook.json`, room **📍 Pook places**): thirteen real places, one per locus, three rooms each, with two sources apiece
(anything from one source is marked *unsure*). Places with a history of war end on *barış*.

## Türkiye Vault (the master copy)

Open `Türkiye Vault/` in Obsidian as a vault and start at **00 Gül**. It works like the Tatar Vault:

| Folder | One note per | What you can edit |
|---|---|---|
| `words/` | word (610) | Properties: english, pos, station, tatar, note |
| `loci/` | locus (13), named by walk number | walk order, stations, opening and closing lines, the word order in each station |
| `pook/` | real place (13) | facts, sources, rooms |
| `songs/` | song or poet-singer | title, singer, writer, summary, sources (never full lyrics) |

| `verbs/` | verb sheet (45), named "<verb> (fiil)" | a table per tense (+ yes / − no for ben … onlar) to fill in; … = not yet |

Everything under **## My notes** in a note is yours and is never overwritten, and a verb sheet you have started is
never overwritten either. After editing, **double-click `build_turkish.bat`** (or the *Gul build (Turkish)* Desktop
shortcut from `make_shortcuts.ps1`). It runs these steps, checks them, and offers to start the app:

```
python tools/turkish_vault.py build     # vault -> words.tsv, stations.json, verbs.json, pook.json, songs.json
python tools/build_turkish_mind.py      # -> app/data/turkish
```

`python tools/turkish_vault.py check` runs in the health check, and a test keeps every note within three links
of **00 Gül** with no broken links.

## Where things live

| File | What it is |
|---|---|
| `words.tsv` | Generated from the vault. One line per word: station (`Istanbul 2`), Turkish, English, part of speech, Tatar twin (optional), memory note (optional) |
| `stations.json` | Generated from the vault: the loci in walk order and their stations (names, opening and closing lines). Station numbers follow this order |
| `../../tools/build_turkish_mind.py` | Builds `app/data/turkish/words.json` and `loci.json`. `--check` runs in the health check |
| `../../app/data/turkish/pook.json` | Hand-kept pook: five real places, three rooms each (Giriş, Merkez, Manzara), "Burada … var." |
| `../../app/data/net/twins_tur_tat.json` | Apertium Turkish–Tatar dictionary (GPL-3.0), made by `tools/build_twins.py --pair tur-tat` |

Edit the vault, never the generated files.

## Şiir ve Şarkı (songs and poets)

Room **🎶 Şiir ve Şarkı**, from the hand-kept `app/data/turkish/songs.json`: songs and poet-singers tied to the walk
(İbrahim Tatlıses's "Ağrı Dağı", Âşık Veysel's "Uzun İnce Bir Yoldayım"…). Each card has the title, the singer, the writer,
our own one-line summary, the palace words it uses and its sources. **Never full lyrics** (they belong to their writers).

## Tatar twins

309 of the 530 words show their Tatar equivalent ("In Tatar: …"). A twin typed in a word note's `tatar` Property must be found in our Tatar data or in Apertium; otherwise the build stops. Where Apertium gives exactly one
Tatar word, it is used automatically. These are machine-translation pairs, so a twin is a *likely* equivalent:
some are true cognates (kız / кыз, yol / юл), some are only translations (çorap / оек). `-` in the twin column means
"no twin" (used where Apertium's guess was wrong).

## Not yet (next pull requests)

- **Türkiye StoryMap**: an offline map of the places with their stories

- Dictionary and example sentences (Tatoeba, Wiktionary, FLORES+), downloaded on the laptop
- Turkish Verb Lab: its own engine (vowel harmony) that fills the verb sheet, and the worksheet modes of the Tatar one
  (the 📇 Verb Sheet room already shows the sheet in three columns; see `docs/turkish-plan.md`)
- Offline clips: `python tools/turkish_voice/make_audio_tr.py --limit 20` (MMS Turkish voice, CC BY-NC) writes `audio_tr/<key>.mp3`; `stop_recording.bat` pauses it.
- Recorded clips (Edge Turkish voices Emel and Ahmet) in `audio_tr/`. Until then gTTS's Turkish voice speaks
- A Turkish tab in the browser app (`web/bashtat.html`)

## Verb sheets are filled by the engine

`tools/turkish_verbs.py` writes every `…` cell of the 45 sheets in `Türkiye Vault/verbs/` (7 tenses, yes and no, 6 persons: 3,780 forms) by rule: vowel harmony, d/t, git-/et- softening (gidiyor, kaybeder), ye-/de- (yiyor), the 13 aorist -ir verbs (alır, gelir), future k/ğ (geleceğim). It never overwrites a cell you typed, so correct any form by ear in Obsidian and run `build_turkish.bat`. Checked against 28 known forms in `tests/test_turkish_verbs.py`. `python tools/turkish_verbs.py yürümek` prints any verb.

## Open words and sentences

`tools/import_open.py` now reads Turkish too: Wiktionary via kaikki.org (`kaikki/turkish.jsonl`), Tatoeba (`tatoeba/tur_sentences.tsv`; the 12,000 shortest lines with a palace word first) and FLORES+ `tur_Latn` with its Tatar twin. The files are downloaded on the PC into `open_data/`.

## Landmarks: houses of worship and their words (20 December 2026)

Nine new stations add 90 words for the buildings people pray, rest and meet in, each tied to a pook place:
Ayasofya and Süleymaniye (İstanbul), Bursa Ulu Cami, the three houses of Kemeraltı (mosque, synagogue and church, İzmir),
Alaeddin Tepesi and the Mevlevi words (Konya), Hacı Bayram beside the Temple of Augustus (Ankara), İshak Paşa Sarayı (Ağrı),
Trabzon Ayasofyası, Kul Şerif beside the Annunciation Cathedral (Kazan) and Sinop Kalesi, a prison that became a museum.
Places with only one source are marked "unsure"; places with a conquest history end on a peace word.

## Material culture (20 December 2026)

Eight new stations (80 words) and eight pook places for crafts and arts: an ebru studio and a coffeehouse (İstanbul),
an İznik tile kiln and the Karagöz shadow theatre (Bursa), a kilim loom, Çatalhöyük and Nasreddin Hoca's Akşehir
(Konya), and the felt yurt (Kazan), a bridge to Bashkort Mind's тирмә. Bashkort Mind gained a kurai workshop, a felt
yurt, the Ural range of the Ural-batyr epic and silver-and-coral ornaments; Tatar Mind an ichigi workshop, shamail,
the Sabantuy field and Tukay's Shurale forest. Station numbers moved, so the station pictures were renamed to follow
them and net/station_ocm.json was renumbered (plus themes for the new stations).
