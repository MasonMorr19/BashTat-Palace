# Turkish Mind (Türkçe), codename Gül (rose) — the third BashTat palace

Turkish joins Bashkort Mind and Tatar Mind in the same app. Pick **🌹 Turkish Mind (Gül)** in the sidebar.

## The walk

Five loci, 26 stations, 260 words. Each station has an opening and a closing line.

| Locus | Stations | What you learn there |
|---|---|---|
| İstanbul 🌉 | 1–6 | greetings, numbers 1–10, the bazaar, the ferry, colours, question words |
| Ankara 🏠 | 7–12 | family, the home, days, seasons, school and work, I/you/this |
| Bursa 🧵 | 13–18 | the body, clothes, nature, weather, animals, food |
| Konya 🌀 | 19–24 | peace words (barış, huzur, dostluk…), feelings, verbs, joining words |
| Kazan 🌉 | 25–26 | the bridge to Tatar Mind: Turkish words with Tatar twins, numbers 20–1000 |

## Where things live

| File | What it is |
|---|---|
| `words.tsv` | **The one source.** One line per word: station, Turkish, English, part of speech, Tatar twin (optional), memory note (optional) |
| `stations.json` | The loci and stations (names, opening and closing lines) |
| `../../tools/build_turkish_mind.py` | Builds `app/data/turkish/words.json` and `loci.json`. `--check` runs in the health check |
| `../../app/data/turkish/pook.json` | Hand-kept pook: five real places, three rooms each (Giriş, Merkez, Manzara), "Burada … var." |
| `../../app/data/net/twins_tur_tat.json` | Apertium Turkish–Tatar dictionary (GPL-3.0), made by `tools/build_twins.py --pair tur-tat` |

Edit `words.tsv` or `stations.json`, then run `python tools/build_turkish_mind.py`. Never edit the JSON by hand.

## Tatar twins

186 of the 260 words show their Tatar equivalent ("In Tatar: …"). A twin typed by hand in
`words.tsv` must be found in our Tatar data or in Apertium; otherwise the build stops. Where Apertium gives exactly one
Tatar word, it is used automatically. These are machine-translation pairs, so a twin is a *likely* equivalent:
some are true cognates (kız / кыз, yol / юл), some are only translations (çorap / оек). `-` in the twin column means
"no twin" (used where Apertium's guess was wrong).

## Not yet (next pull requests)

- Dictionary and example sentences (Tatoeba, Wiktionary, FLORES+), downloaded on the laptop
- Turkish verb engine (vowel harmony) and a Verb Lab worksheet like the Tatar one
- Recorded clips (Edge Turkish voices Emel and Ahmet) in `audio_tr/`. Until then gTTS's Turkish voice speaks
- A Turkish tab in the browser app (`web/bashtat.html`)
