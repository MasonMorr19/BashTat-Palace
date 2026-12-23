# Architecture

How BashTat Palace is built, and why it is built that way. The [README](README.md) says what it does; this page records the decisions behind it. Each one gives the choice, the reason, and what it costs.

## The shape in one picture

```
 MASTER COPIES                    BUILDERS (tools/)               WHAT PEOPLE OPEN
 ─────────────                    ─────────────────               ────────────────
 Tatar Vault (Obsidian)      ──▶  vault.py, build_tatar_mind ─┐
 Türkiye Vault (Obsidian)    ──▶  turkish_vault,              │   app/data/  ──▶  Streamlit app
                                  build_turkish_mind          ├─▶    │
 Bashkir palace (imported)   ──▶  build_bashkir_mind          │      ▼
   + bashkir_new_stations.json                                │   build_explorer
 Shared walks (words.tsv)    ──▶  nature_walk ────────────────┘      │
                                                                     ├──▶  explorer/data.js  (PC app)
 Clips and pictures ─────────────────────────────────────────────────┤──▶  web/bashtat.html  (one file)
                                                                     └──▶  build_artifact    (web version)

 app/data + net/roots.json   ──▶  build_net  ──▶  net/bashtat_net.json, .cypher, web/net.html
```

Data flows one way, left to right. Nothing on the right is edited by hand.

## Decisions

### 1. The source is the master; everything else is generated

**Choice.** Words live in Obsidian notes and small hand-kept files. Scripts build all app data from them. Every main builder has `--check`, which CI runs.

**Why.** The same word appears in a walk, the dictionary, review, the graph and three versions of the app. Five hand-kept copies would drift apart. With one source, a correction is made once.

**Cost.** Generated files are committed, so pull requests look large, and two branches can conflict in `explorer/data.js`. The answer is to rebuild it, never to merge it by hand.

### 2. Builders give the same result every time

**Choice.** Running a builder twice changes nothing the second time.

**Why.** This is what makes `--check` possible: build in memory, compare with the file, and fail if they differ.

### 3. A palace is a tree; the vocabulary is a graph

**Choice.** The walk is a strict tree: palace → locus → station or Perch → room → words. BashTat Net is a separate directed graph with typed edges (`twin`, `theme`, `root`, `perch`, `at`, `translation` and others).

**Why.** Memory needs one fixed order to walk. Meaning does not have one: *сәлам* belongs to a greeting, to peace, to a root shared with Turkish *selam*, and to a Bashkir twin, all at once. Forcing that into the walk would break the walk.

**Cost.** Two structures to keep in step. `tests/test_net.py` checks for broken links and for unlabelled guesses.

### 4. Turkic verbs are assembled, not listed

**Choice.** `tools/tatar_verbs.py` builds a form from ordered pieces: stem, negative, tense, person. It returns the pieces with their kinds, not just the finished word:

```
бармадым  =  бар (stem) + ма (neg) + ды (tense) + м (pers)
```

**Why.** Tatar is agglutinative: endings line up after the stem, and each has one job. Vowel harmony (бар + **ма**, but кил + **мә**) and voicing are rules applied to a slot. A list of 157 verbs × 7 tenses × 6 persons × yes/no would hide those rules and hold thousands of chances for a typo. Keeping the pieces also gives the colour key and the spot-the-mistake quiz for free.

**Cost.** Irregular verbs need marked exceptions. Where older worksheets disagreed, the reasoning is in [docs/tatar-verb-engine.md](docs/tatar-verb-engine.md).

### 5. One engine, two languages, one answer table

**Choice.** The verb and case engines exist in Python (builders, tests) and in JavaScript (the offline page).

**Why.** The page must work with no server. Python must check it and name the clips.

**Cost.** Duplicate logic. `tests/test_tatar_verbs.py` holds both to a hand-checked table and compares them with each other for every verb.

### 6. A clip is named after its text

**Choice.** The file name is a hash of the tidied text, and each palace keeps an `index.json`.

**Why.** The same sentence in a walk and in the dictionary shares one recording. A recorder can stop anywhere and resume, because "is it recorded?" is just "does the file exist?".

**Cost.** File names cannot be read by a person. The index is the lookup.

### 7. Two sources, or it is marked

**Choice.** Words for the shared walks and new stations come from a bank that keeps a pair only when two dictionaries agree. Machine-made twins are always `verified: false`. A place fact with one source is `unsure`.

**Why.** No native speaker has reviewed the whole list. The honest move is to show how sure each thing is.

**Cost.** Good words are left out because one dictionary lacks them.

### 8. The imported palace is never touched

**Choice.** `palaces/bashkir/app` stays as it was imported, with an md5 for each file in `PROVENANCE.json`. New Bashkort stations sit in `tools/bashkir_new_stations.json`, and the builder adds them.

**Why.** We can always tell the original from what was added, and import it again.

### 9. Offline and light

**Choice.** Plain JavaScript and CSS, Python's standard library for the server, a local map with no web tiles, and no CDN. Voices and pictures are made on the PC.

**Why.** It has to work behind a VPN, on an old laptop, and in ten years.

**Cost.** No framework conveniences: `explorer/app.js` is one large file.

### 10. Three versions, one content

**Choice.** The PC app and Streamlit carry every recording. The web version leaves some rooms and the dictionary sentence recordings out, by a list in `tools/build_artifact.py`.

**Why.** A web version may hold at most 256 MiB and 512 files. Leaving out bulky extras keeps room for new places, which are the heart of the app.

**Cost.** The versions are not identical. The README's [table](README.md#three-versions-one-content) says exactly how they differ.

### 11. The local server trusts only its own page

**Choice.** `tools/serve.py` checks Host and Origin, takes only JSON saves, starts only the helpers in its `JOBS` list, and never serves private folders.

**Why.** Any website open in the same browser can try to call `localhost`.

### 12. Progress belongs to the learner

**Choice.** Progress stays in the browser. There are no accounts and no tracking. Lanterns only ever light up.

**Why.** Gentle practice is a design goal, and private things should stay private.

**Cost.** Moving to another computer means saving and loading a file in Settings.

## Rules that must stay true

| Rule | Held by |
|---|---|
| Generated files match their sources | each builder's `--check`, run by the health workflow |
| Every station has seven rooms, two words each, fourteen different words | `tools/station_rooms.py` |
| No broken links in the graph; every machine-made twin is unverified | `tests/test_net.py` |
| Both verb engines agree with the answer table and each other | `tests/test_tatar_verbs.py` |
| A new Bashkort place has two sources and only bank words | `tools/build_bashkir_mind.py` |
| Map dots lie inside their own republic, with no web tiles | `tests/test_map.py` |
| Every Streamlit room opens in every Mind | `tests/test_app.py` |
