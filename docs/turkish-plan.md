# Turkish Mind (Gül): plan for steps 4–8

*Written 14 December 2026. Steps 1–3 are done and merged: the walk (13 loci, 44 stations, 440 words,
PRs 42–44), the desktop width rule (PR 45) and the Türkiye Vault as master copy (PR 46).
Target: steps 4–8 merged before 31 December 2026.*

Rules that hold for every step below:

- **One source of truth.** The Türkiye Vault is the master copy. Every new kind of record gets a vault folder,
  and `tools/turkish_vault.py build` writes the app files. Nobody edits generated JSON by hand.
- **Desktop uses the screen.** Above 1100 px, use most of the width: three equal columns where cards repeat.
  Two columns on a narrow window, one on a phone.
- **Big Turkish text.** Turkish words at least 1.5× the body size, so ı/i, ğ, ş and ö/o can be read at a glance.
- **Peace first.** Any place, story or drill that touches war or conquest ends on a peace word
  (*barış*, *ateşkes*, *sulh*, *uzlaşma*). The walk ends on *gül*.
- **Say where it comes from.** Every fact needs two sources, or it is marked *unsure*. Never print full song lyrics or book text.
- **People in their own words.** Name each people's word for a place before ours: Ağrı Dağı / Masis / Çiyayê Agirî.
  Kurdish, Arabic, Laz and Circassian neighbours are described the way they describe themselves.
- **Small PRs.** Each step is one or two PRs, merged only when `health` and `tests` are green.
  Each PR updates the README in the same change.

---

## Step 4 · Turkish Verb Lab

**Goal.** A Verb Lab as good as the Tatar one, with the same 📇 Worksheet look (cards, tense tabs, + / − columns,
chips, practice, print), driven by its own engine. It appears in Turkish Mind in Streamlit and, after step 8,
in the browser app.

### The engine (`tools/turkish_verbs.py` = `explorer/turkish-verbs.js`)

One engine in two languages, with a test that makes Python and JavaScript agree on every form, exactly like
`tatar_verbs.py` / `verbs.js`.

| Piece | What it does | Example |
|---|---|---|
| `stem(inf)` | drop -mek / -mak | gelmek → gel |
| `harmony2(stem)` | e / a by the last vowel | gel → e, al → a |
| `harmony4(stem)` | i / ı / ü / u by the last vowel | gel → i, al → ı, gör → ü, oku → u |
| `soften(stem)` | t → d before a vowel (verbs on a short list) | git → gid-iyor, et → ed-er |
| `tenses` | 7 tabs, matching the Tatar ones | see below |

| Tab (same order as Tatar) | Turkish | Suffix | Ben … (gelmek) | Negative |
|---|---|---|---|---|
| Present | şimdiki zaman | -iyor | geliyorum | gelmiyorum |
| Past | görülen geçmiş | -di | geldim | gelmedim |
| Past (heard) | duyulan geçmiş | -miş | gelmişim | gelmemişim |
| Future | gelecek zaman | -ecek | geleceğim | gelmeyeceğim |
| Will / may | geniş zaman (aorist) | -ir / -er | gelirim | gelmem |
| If | şart | -se | gelsem | gelmesem |
| Command | emir | — | gel! (sen) | gelme! |

**Counterexamples to look for before trusting the engine:**

- **Aorist irregulars.** About 13 one-syllable verbs take -ir/-ır/-ur/-ür instead of -er/-ar
  (*almak → alır, gelmek → gelir, bilmek → bilir, olmak → olur, kalmak → kalır, bulmak → bulur*, …).
  The list comes from two grammars and is checked against Wiktionary's tables.
- **Vowel-ending stems** before -iyor drop or change the vowel: *beklemek → bekliyor, yemek → yiyor, demek → diyor*.
- **t → d:** *gitmek → gidiyor, etmek → ediyor*, but *bitmek → bitiyor* (no change). Only a list will do.
- **Negative aorist** in the 1st person: *gelmem, gelmeyiz* (not *gelmezim*).
- **Loan verbs** with *etmek / olmak* (*inşa etmek*, *affetmek*): only the *etmek* part changes. These are shown
  grey/plum, like Tatar compounds.

**Data:** a vault folder `Türkiye Vault/verbs/`, one note per verb (infinitive, English, category, irregular
flags, a memory scene, the station it lives at). It is built into `app/data/turkish/verbs.json`. The start list
is the 40 verbs already in the walk; grow it to 150.

**Sources (check only, never copy):** Wiktionary conjugation tables (CC BY-SA, checked by machine in a test),
plus a Turkish reference grammar the user owns, if they have one. Each irregular gets a note
that says where it came from.

### Layout: Worksheet, desktop

```
┌─ Turkish Mind · Verb Lab ──────────────────────────────────────────────────────────────────────┐
│ [📇 Worksheet] [📊 Chart] [🧱 Build a form] [✍️ Fill in] [🔍 Spot the mistake] [🎡 Wheel]       │
│ 🔍 Search a verb (Turkish or English)              [👁 PRACTICE] [🖨 PRINT]                     │
│ ALL  MOTION  DAILY LIFE  SPEECH & MIND  FEELINGS  PEACE  · ● e/i front  ● a/ı back  ● etmek    │
├──────────────────────────────┬──────────────────────────────┬──────────────────────────────────┤
│ gelmek 🔊                    │ gitmek 🔊   t→d              │ barışmak 🔊                       │
│ to come · Kazan 1            │ to go · Konya 3              │ to make peace · Sinop 3           │
│ PRESENT PAST HEARD FUT …     │ PRESENT PAST HEARD FUT …     │ PRESENT PAST HEARD FUT …          │
│        + YES     − NO        │        + YES     − NO        │        + YES      − NO            │
│ Ben  geliyorum  gelmiyorum   │ Ben  gidiyorum  gitmiyorum   │ Ben  barışıyorum  barışmıyorum    │
│ Sen  geliyorsun gelmiyorsun  │ Sen  gidiyorsun gitmiyorsun  │ …                                 │
│ …                            │ …                            │                                   │
│ note: aorist gelir (irreg.)  │ note: git- → gid- + vowel    │                                   │
└──────────────────────────────┴──────────────────────────────┴──────────────────────────────────┘
   three equal columns > 1100 px · two ≤ 1100 px · one on a phone
```

**PRs:** 4a engine + tests + verbs.json (about 2 days). 4b Streamlit Verb Lab room for Turkish Mind with
Worksheet / Chart / Fill-in (about 1 day).

---

## Step 5 · Dictionary and example sentences

**Goal.** A 📖 Dictionary room and tab for Turkish, the same as Tatar's. Palace words come first, then open
dictionary entries, then example sentences, each with its source and a 🔊.

| Source | What | Licence | Where it is downloaded |
|---|---|---|---|
| Tatoeba (tur + eng links) | sentence pairs | CC BY 2.0 FR | your PC (blocked in the cloud) |
| kaikki.org Wiktionary (Turkish) | entries, glosses, forms | CC BY-SA | your PC (blocked in the cloud) |
| FLORES+ `tur_Latn` dev/devtest | 2,000 careful sentences, aligned with Bashkir and Tatar | CC BY-SA 4.0 (terms you already accepted) | your PC, `hf download` |
| Apertium tur-tat (done) | 3,536 Turkish–Tatar pairs | GPL-3.0 | in the repo already |

- `tools/import_open.py` gains a `turkish` palace. It keeps the **peace-first filter** (`calm()`, which drops
  lines with violent English) and caps at about 8,000 sentences.
- A Turkish sentence keeps its FLORES line number, so the same sentence can be shown in Turkish, Tatar and Bashkir
  side by side. That three-language line is the Kazan bridge in sentence form.
- Steps on your PC (Remote Control): download into `Desktop\bashtat_git\open_data\turkish`, import, commit locally,
  and push after your typed "push".

### Layout: Dictionary, desktop

```
┌─ 📖 Sözlük · Dictionary ───────────────────────────────────────────────────────────────────────┐
│ 🔍 barış                                                                                        │
├──────────────────────────────┬──────────────────────────────┬──────────────────────────────────┤
│ IN THE PALACE                │ DICTIONARY (Wiktionary)      │ SENTENCES (Tatoeba · FLORES+)    │
│ barış 🔊  peace              │ barış n. peace; reconcil.    │ Barış istiyoruz. 🔊              │
│ Konya 1 · In Tatar: тынычлык │ barışmak v. to make peace    │  We want peace.        Tatoeba # │
│ barışmak 🔊 to make peace    │ barışçı adj. peaceful        │ tr · tt · ba  (FLORES 0412)      │
│ Sinop 3                      │ source · CC BY-SA            │  … 🔊 🔊 🔊                       │
└──────────────────────────────┴──────────────────────────────┴──────────────────────────────────┘
```

**PRs:** 5a importer + data (about 1 day plus your PC time). 5b Dictionary room (half a day).

---

## Step 6 · Türkiye StoryMap

**Goal.** Türkiye's own offline map, like the Philippines StoryMap (Lambat) and Diwa's Mapa: no web tiles, so it
works behind a VPN. Each of the 13 places is a story you can walk.

- **Map data:** Natural Earth outlines for Türkiye's provinces, coasts and lakes. They are built by
  `tools/build_map.py --region turkey` into `explorer/map/turkey-map.js`, using the same recipe as `volga-map.js`.
  Natural Earth is public domain.
- **Points:** each pook place from the vault, using coordinates only when a source gives them (5 still to add).
  Each point has a line along the walk order, ending at Sinop 🕊️. Kazan is drawn as an arrow off the map edge:
  "across the Black Sea to Tatar Mind".
- **Story panel:** for each place, the locus's opening line, the pook facts, the three rooms (*Burada … var.*), the
  song from 🎶 Şiir ve Şarkı if there is one, and *Learn more* links. Every story ends on its peace word.
- **Public or private:** this plan assumes **public in the repo**, with no personal details, like the Philippines map.
  Anything personal (your friend from Turkey, your own memories) goes only in the private Agidel Knowledge Bridge,
  unless you say otherwise.

### Layout: StoryMap, desktop

```
┌─ 🗺️ Türkiye StoryMap ──────────────────────────────────────────────────────────────────────────┐
│ ┌──────────────────────────────────────────────────────────┐ ┌───────────────────────────────┐ │
│ │        Black Sea   ⑪Trabzon …… ⑬Sinop🕊️  → Kazan (Tatar)  │ │ 13 · Sinop 🕊️                 │ │
│ │  ①İstanbul ②İzmit ③Düzce                                 │ │ the harbour of peace          │ │
│ │   ④Bursa   ⑧Ankara                ⑩Ağrı Dağı             │ │ Diogenes · lighthouse · vows  │ │
│ │ ⑤Troy                                                     │ │ Giriş: Burada fıçı var. 🔊     │ │
│ │ ⑥İzmir     ⑦Konya            ⑨Batman                      │ │ Merkez: … 🔊  Manzara: … 🔊    │ │
│ │                    Mediterranean                          │ │ 🎶 song · 📚 sources · unsure  │ │
│ └──────────────────────────────────────────────────────────┘ │ ◀ previous     next ▶          │ │
│   map about two thirds wide · story one third (stacked on a phone) └───────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

**PRs:** 6a map data + Streamlit room (1 day). 6b browser-app Map tab for Turkish (half a day, comes with step 8).

---

## Step 7 · Recorded voice on every button

**Goal.** Every 🔊 in Turkish Mind plays a recorded clip, not Google's online voice. It should work offline and sound natural.

- **Voice:** Microsoft Edge neural voices **tr-TR Emel** (female) and **tr-TR Ahmet** (male), the same way Diwa
  uses Blessica and Angelo. Turkish is one of the languages Edge supports well. Your ear decides between them (a
  15-line A/B page first).
- **Recorder:** `tools/turkish_voice/make_audio_tr.py` reads every playable text (words, station lines, pook
  sentences, song titles, verb forms from step 4, dictionary sentences from step 5). It writes `palaces/turkish/audio_tr/<md5>.mp3`
  plus `index.json`, with the same key as `mms_clip()`. `tools/audio_gaps.py` learns the turkish palace so gaps
  are listed.
- **Where it runs:** on your PC only (Microsoft speech is blocked from the cloud). It runs in chunks of 500 and
  stops at a `STOP` file. Our estimate is about 6,000 clips in 2–3 hours.
- **Crisp endings:** each clip gets 0.3 s of silence after it, as with Tatar.

```
┌─ Voice check (desktop) ────────────────────────────────────────────┐
│ line                     │ Emel 🔊 │ Ahmet 🔊 │ your pick           │
│ Barış ve sevgi.          │  ▶      │  ▶       │ ( ) Emel ( ) Ahmet  │
│ Burada deniz feneri var. │  ▶      │  ▶       │ ( ) Emel ( ) Ahmet  │
│ … 15 lines with ı/i, ğ, ş, ö/o, ü/u and long words …              │
└────────────────────────────────────────────────────────────────────┘
```

**PRs:** 7a recorder + A/B page (half a day). 7b clips, pushed after your typed "push" (your PC time).

---

## Step 8 · Turkish tab in the browser app, and the README

**Goal.** The one-file browser app (`web/bashtat.html`) gets a third palace button, **🌹 Türkçe · Turkish
palace**, with Palace, Review, Verb Lab, Dictionary, Map and TV. It should work offline from one file, like the others.

- `tools/build_explorer.py` reads `app/data/turkish/*` (words, loci, pook, songs, verbs, lexicon, examples) and the
  clip index. `--check` stays in the health check.
- **Palace tab:** the walk as cards, three columns on desktop. Each station card has its opening line, word chips
  (🔊, *In Tatar*), and its closing line.
- **Review tab:** the same gentle Leitner boxes (0, 1, 2, 4, 8, 16 days), shown as lanterns lit and not as a streak.
- **Study files:** the Anki deck and printable PDF gain a Turkish sub-deck.
- **README:** a Turkish Mind section with a guide to every room, and the palace switch on the first screen.

### Layout: browser app, desktop

```
┌ БашТат · BashTat  [Башҡорт] [Татар] [🌹 Türkçe] │ [🏛 Palace] [🔁 Review] [🧩 Verb Lab] [📖 Sözlük] [🗺️ Map] [📺 TV] ┐
├─────────────────────────────┬─────────────────────────────┬─────────────────────────────┤
│ 1 · İstanbul 🌉             │ 2 · Kocaeli (İzmit) 🏗️      │ 3 · Düzce 🏛️                │
│ Galata Köprüsü              │ İzmit Körfezi               │ Konuralp                    │
│ 🌅 Merhaba! Hoş geldiniz.   │ 🌅 İşçiler fabrikaya…       │ 🌅 Burada antik bir…        │
│ [merhaba🔊][selam🔊 сәлам] …│ [fabrika🔊][işçi🔊 эшче] …  │ [antik🔊][tiyatro🔊] …      │
│ 🌙 Hoşça kal. Güle güle.    │ 🌙 İyi yolculuklar!         │ 🌙 Taşlar eski, şehir yeni. │
└─────────────────────────────┴─────────────────────────────┴─────────────────────────────┘
```

**PRs:** 8a explorer data + Palace/Review tabs (1 day). 8b Verb Lab, Dictionary and Map tabs, study files and README (1 day).

---

## Order, size and timing (rough estimate)

| Step | PRs | My time | Your PC time | Ready by (aim) |
|---|---|---|---|---|
| 4 Verb Lab | 2 | ~3 days | — | 18 Dec |
| 5 Dictionary + sentences | 2 | ~1.5 days | ~1 h downloads | 20 Dec |
| 6 StoryMap | 1–2 | ~1.5 days | — | 22 Dec |
| 7 Voice | 2 | ~0.5 day | ~2–3 h recording | 24 Dec |
| 8 Browser tab + README | 2 | ~2 days | — | 28 Dec |

That leaves a few days of slack before 31 December. Steps 4 and 6 do not need your PC, so they can go first, while
step 5's downloads wait for a moment when your laptop is on.

## Open questions

1. **The rose poem** your friend showed you: please send a line or a photo, and it gets its own card in 🎶 Şiir ve Şarkı.
2. **StoryMap public or private?** This plan says public, with no personal details.
3. **Voice:** Emel or Ahmet as the main voice, decided on the A/B page in step 7.
4. **More songs and poets** for 🎶 Şiir ve Şarkı (each needs two sources): Neşet Ertaş, Yunus Emre, Pir Sultan Abdal,
   Zülfü Livaneli (Nazım Hikmet's poems), Barış Manço. Tell me which ones matter to you.
5. **A Turkish grammar book** for checking the verb engine: if you own one (PDF or paper), it would help us settle
   the irregular verbs. It would only be used for checking, never copied.
