# BashTat Palace · БашТат

> *Тыныслыҡ · Тынычлык · Barış · Мир.* Peace, in the app's four languages. Walk a place, meet two words in a picture, hear them, and keep them.

**BashTat** is one offline study app for **Bashkir**, **Tatar**, **Turkish** and **Russian**, built as a set of memory palaces. Each language is a **Mind** with its own walk, words, voice, progress and colours:

- **The Vaults and word files** are the master copies: two Obsidian vaults (Tatar and Turkish), the imported Bashkir palace, and cross-checked word lists.
- **The app** reads them and turns them into practice: places to walk, painted scenes, recorded voices, gentle review, a verb lab, maps and a word graph. It works with no internet.

Sister project: [**Diwa ng Tahanan**](https://github.com/MasonMorr19/Diwa-ng-Tahanan), the Tagalog Mind.

**Explore the 3D world:** [Memory Palace VR](#3d-memory-palace-vr) is a self-contained browser/WebXR app included in this repository. Walk the cities, tour the cultural halls and practice languages in a shared world.

**The colour key.** Turkic verbs are built from pieces, and the Tatar Verb Lab colours every piece by its job. One raw word becomes a small sentence:

| Raw | Coloured | Read it |
|---|---|---|
| **бармадым** | 🟦 бар · 🟥 ма · 🟨 ды · 🟩 м | go · not · did · I = *I did not go* |

🟦 stem · 🟥 not · 🟨 tense · 🟩 person. The app is not only flashcards: one tested engine builds each Tatar form from these pieces, so every form in the Verb Lab chart follows the same rules.

**Build a memory level:** [BLUE ATLAS · shared level-building handbook](docs/blue-atlas-level-building.md) gives BashTat and Diwa a common method for turning a sourced word into a mental image, anchor, tether, interactive scene, spaced rehearsal and portable learning material. It includes one complete Bashkort and one Tagalog exercise proposal, the offline Design Lab and Pulse experiments, graphics/TV planning and a Claude/Qwen/Codex handoff. The handbook distinguishes tested prototypes from future integration.

---

## Contents

- [3D Memory Palace VR](#3d-memory-palace-vr)
- [Project scope and release status](#project-scope-and-release-status)
- [Hermes Peace Bot companion setup](docs/hermes-peace-bot.md)
- [BLUE ATLAS: evolution of the agent workshop](#blue-atlas-evolution-of-the-agent-workshop)

1. [At a glance](#at-a-glance)
2. [The idea](#the-idea)
3. [Repository layout](#repository-layout)
4. [Quick start](#quick-start)
5. [The four Minds](#the-four-minds)
6. [The memory palace](#the-memory-palace)
   - [Shared illustrated walks](#shared-illustrated-walks)
   - [Seven pictures at every station](#seven-pictures-at-every-station)
   - [Perches: places within a locus](#perches-places-within-a-locus)
7. [The app, room by room](#the-app-room-by-room)
8. [Three versions, one content](#three-versions-one-content)
9. [Words and where they come from](#words-and-where-they-come-from)
10. [Voices and recordings](#voices-and-recordings)
11. [Pictures](#pictures)
12. [BashTat Net: the word graph](#bashtat-net-the-word-graph)
13. [TV, radio and live captions](#tv-radio-and-live-captions)
14. [Windows helpers](#windows-helpers-double-click)
15. [Editing and rebuilding](#editing-and-rebuilding)
16. [Health checks, tests and CI](#health-checks-tests-and-ci)
17. [How changes are made](#how-changes-are-made)
18. [Conventions for anyone editing](#conventions-for-anyone-editing)
19. [Privacy, sources and licences](#privacy-sources-and-licences)
20. [What is not certain yet](#what-is-not-certain-yet)
21. [Roadmap](#roadmap)
22. [Glossary](#glossary)

---

## 3D Memory Palace VR

**Optional development companion:** [Hermes Peace Bot on Windows, Debian and Fedora](docs/hermes-peace-bot.md) explains private Telegram access to a containerized Hermes agent, reviewed project handoffs and draft voice-production planning. The bot is not part of the offline VR runtime, and no private credentials or audio are required.

**VR narrator.** Mason is a computer-made guide for Palace rooms and Peace Commons.
Press **Alt+N** to turn narration off or on. Captions marked “not recorded yet” have no audio.
See the [narrator guide](app/vr-expanding-world/README.md#public-narrator).

**Words to touch, hear and taste:** [stop at one thing, rub it, hear it, think of its taste, then recall its word](app/vr-expanding-world/memory-levels/README.md). Eleven things in five languages, and two short walks. In the palace, press **Touch and taste**.

**The Road to Peace:** [a playable night road through the BashTat Net](app/vr-expanding-world/road-to-peace/README.md). Seven gates teach cousins, a sound rule, false friends and real word links, and end on peace in five languages. Open `app/vr-expanding-world/road-to-peace/index.html` on its own, or follow a lantern from seven palace rooms of the VR world. The voices are computer-made drafts, and no native speaker or real headset has checked it yet.

**The Rider at the Edge (first perch story, draft):** [a seven-room story at the Salawat Yulayev monument](app/perch-stories/README.md), as pictures and as a 3D/VR walk. Every Bashkort word is a thing you can see, and its sound comes from that thing. Words you forget twice go to a curator, who offers three new ways to remember; you choose. Run `python app/perch-stories/ufa_salawat/studio.py`. Narrator recordings are not included, so its words are captions until you make them. Not native-reviewed, and not yet tested in a real headset.

**Public Character Studio (V78 asset checkpoint):** [Open the studio source and rig testing guide](app/vr-expanding-world/character-rig/README.md). With the VR server running, visit its /character-studio/ page for the two original 22-joint characters and seven motions. The existing public world remains unchanged.

**Public browser world: V58 foundation, V64 Natural World and subsequent public additions.** The complete public browser app lives in [app/vr-expanding-world/](app/vr-expanding-world/README.md), alongside the existing BashTat study tools. Its 3D engine, map data, textures, models, original ambient soundtracks and dialogue scripts are bundled locally. No cloud account, API key, game-engine installation or private laptop files are needed to explore the public world.

### Walk, explore and learn

- Explore 21 memory stops across Ufa, Kazan and an imagined Tahanan, and eight mapped districts with 16 Perches, including Pasig, Bulacan and Istanbul. The Istanbul atlas is a new travel destination, not yet a full living-city route.
- Ride three guided tour buses with English captions, walk mapped streets and connected sidewalks, and visit cafes, schools, arenas and three grand cultural halls with stained glass, artifacts and varied NPC attire.
- Discover a changing day/night cycle, directional light, seasonal effects, moving traffic and street lamps.
- Practice Bashkort, Tatar, Tagalog, Turkish and Russian with 120 draft NPC dialogue takes (three alternatives for each of eight intents per language). The dialogue [recording kit](app/vr-expanding-world/recording-kit/Dialogue-Recording-Script.md) is included for native-speaker review and recording.

### Launch on a desktop or Quest

From the repository root, with Python 3 installed:

```sh
cd app/vr-expanding-world
python -m http.server 8673 --bind 127.0.0.1
```

On Linux/macOS, use `python3` if that is your Python executable. Open [http://localhost:8673/](http://localhost:8673/) in a WebGL-capable browser. Use WASD to walk, N/P to choose the next/previous target, T to teleport and E to reveal words. Open **Streets & learning** for the World atlas, guided tour bus and dialogue controls.

For Meta Quest with Developer Mode, USB debugging and Android Platform Tools already set up, connect the headset via USB and run:

```sh
adb reverse tcp:8673 tcp:8673
```

Open `http://localhost:8673/` in Quest Browser, then select **Enter VR**. To prepare for offline use, choose **Prepare offline copy**, wait for it to finish, then refresh the same address once before disconnecting. Desktop browser loading, offline entry and interactions were verified; physical Quest/controller testing remains pending.

### Public and personal editions

The public checkpoint is self-contained for exploration, with captions, attributed public word and dialogue recordings, and original ambient sound. Personal narrator recordings, private pronunciation data and unauthorized media are excluded. Some audio remains draft or caption-only; the separate Studio Voices package is not a complete runtime update. Mapped buildings are stylized approximations, not survey-quality recreations. See the [VR README](app/vr-expanding-world/README.md), [QA report](app/vr-expanding-world/QA.md) and [map source register](app/vr-expanding-world/MAP%20SOURCES%20V58.md) for details, licenses and limitations.

Development checkpoints are published every three versions (V58, V61, V64, V67, and so on), via reviewed pull requests. Merge only when tests and privacy checks pass; preserve earlier builds and hold any unsafe or conflicting changes.

---

## BLUE ATLAS: evolution of the agent workshop

BLUE ATLAS is the shared development and review workflow connecting the language palaces. It is **inspired by GitHub's pull-request process**, but does not replace Git, the vaults or the offline applications. Each task has an owner, a portable handoff, a reviewed draft, an explicit approval and a record of what changed. Research approval is not permission to record audio or release an application.

**Choose the workflow per idea.** Standalone legacy builds are a place to explore without a six-agent approval cycle; an individual assistant can provide a targeted manual draft; and the Unified Agent Workbench is available for coordinated research and review when the owner chooses to advance a candidate. The v3.3 Experiment Desk adds an editable idea backlog with mode, priority, status, revision history and manual briefs. New candidates require their own scope and never inherit the pilot's approvals. v3.3 is now the authoritative live staging board after owner acceptance; all release and privacy gates still apply. See the [Workbench's own README and portable source](tools/blue-atlas-workbench/README.md).

### From containers to one shared workbench

```text
Debian Container Pilot (also verified on Fedora)
    -> Palace Audio Library
    -> BLUE ATLAS Agent Workshop
    -> Agent Workbench V1 and V2
    -> Unified Agent Workbench
```

| Stage | What it established |
|---|---|
| Debian Container Pilot | Isolated, rootless Podman workers on Debian and Fedora; the same task packet passed nine deterministic container checks on each. Windows uses Docker for the existing isolated Hermes companion. |
| Palace Audio Library | A local catalog for comparing recordings, exact script IDs, languages, source and rights metadata, pronunciation flags and missing lines before spending recording credits. |
| Agent Workshop | A shared task list and portable Markdown/JSON handoffs between research, language review, audio planning, engineering and cultural review. |
| Workbench V1 and V2 | Manual prompts, local browser review, saved drafts and reusable task packets. |
| Unified Agent Workbench | A single authoritative local board, SQLite-backed revisions and approvals, downstream invalidation when upstream material changes, and a shared authenticated link between Debian and Fedora. |

### The agent team

```text
Research & language       Dialogue & audio       World engineering        Cultural review
      Qwen              ->     Claude         ->   ChatGPT / Codex       -> Peace Bot (Barış)
         ^                       ^
         +-- Sauna / Kimi -------+   optional independent research and review

              BLUE ATLAS task packets / Hermes Agent container workflow
```

- **Qwen** compares multilingual expressions, sources and uncertainties. **Claude** prepares scripts, pronunciation review flags, audio reuse and credit estimates. **ChatGPT/Codex** builds and tests isolated staging previews and proposes world integration.
- **Peace Bot (Barış)** is the independent cultural and sourcing review lane. **Sauna** is an optional WhatsApp/web research companion and **Kimi** an optional research/agent lane. Their reports are reviewed before entering the shared handoff; they are not required for the main path.
- **Hermes Agent** is the intended coordinator and container-based execution layer. The Windows Hermes container and rootless Linux worker pilots are established; cross-provider calls, automatic Telegram/WhatsApp routing and unattended multi-agent execution are **not yet live**. Current handoffs are manual, portable JSON/Markdown packets and local command previews.
- The Workbench runs independently of the offline Palace runtime. A task moves through draft, review and approval; the next lane receives approved material. The human reviewer can reject or revise a draft. A GitHub pull request and normal project tests are still required for release.


**Three bot transports:** Memory Palace Bot (task status and learning), Claude Bot (dialogue/audio planning through its separate Claude Code channel), and Peace Bot/Barış (Hermes-based cultural review). They use unique bot identities; they do not automatically see each other's histories or share credentials. See the [BLUE ATLAS operational workflow](docs/blue-atlas-agent-workflow.md) for current status, manual packet routing, staging gates and the proposed R/Obsidian research worker.

### First staged pilot: BA-PILOT-001

The first shared pilot is a fictional Tagalog jeepney learning journey (boarding, fare and alighting). Qwen researched wording; Claude prepared a 19-line bilingual script; Codex built a separate silent caption preview using those exact lines. The local draft has 18 unique potential speech recordings; the preview passed 18 browser interaction checks on each Linux laptop. It is **not a released Palace scene**, not a claim about a real transit route, and not fluent-speaker-approved. The owner returned Peace Bot's independent staging review: PASS for caption-only staging, HOLD for cultural/linguistic approval, recording and release pending human fluent review. Audio generation, private voice use, spending, publication and map changes require separate approval.

The approach is portable to Windows, Debian and Fedora, and keeps the private task state, credentials, personal recordings and unlicensed drafts outside Git. Only reviewed, redistributable project material belongs in the public repositories.

See the [Hermes Peace Bot companion setup](docs/hermes-peace-bot.md) and the sister [Diwa ng Tahanan project](https://github.com/MasonMorr19/Diwa-ng-Tahanan) for the Tagalog learning context.

---

## At a glance

<!-- counts:start -->
| | 🦅 Bashkort | 🕌 Tatar | 🌹 Turkish | 🌲 Russian |
|---|---:|---:|---:|---:|
| Own loci | 11 | 14 | 13 | 2 |
| Own stations | 11 | 54 | 61 | 18 |
| Own Perches | 19 | 10 | 31 | 0 |
| Different words in the walks | 626 | 915 | 1,049 | 553 |
| Dictionary entries | 7,559 | 1,362 | 46,032 | 52,379 |
| Example sentences | 1,721 | 8,450 | 13,760 | 14,027 |
| Voice clips | 9,493 | 26,562 | 60,358 | 64,847 |
| Pictures | 221 | 502 | 705 | 305 |

**Shared by all four:** 3 illustrated walks, 23 places, 322 words, each in four languages. Their stations and Perches are counted here, not in the table; their words are counted in every Mind.
**BashTat Net:** 11,215 nodes, 20,785 links. **All together:** 161,260 voice clips and 1,733 pictures.
<!-- counts:end -->

The table is written by `python tools/readme_counts.py` from the app's own data, so it can be refreshed after any change. *Own* means places that belong to one Mind.

---

## Project scope and release status

BashTat Palace and Diwa ng Tahanan are becoming one multilingual, offline-first learning world: a place to explore, remember, listen, speak, tell stories and practice finding common ground. A picture in a gallery becomes a walkable room; a room becomes a memory location (locus); an object, voice or conversation becomes a cue for recall. The goal is understanding and connection, not a score or a streak.

### One learning ecosystem

| Part | Role | Current status |
|---|---|---|
| Knowledge and language | Bashkort, Tatar, Turkish and Russian Minds, with Tagalog in [Diwa ng Tahanan](https://github.com/MasonMorr19/Diwa-ng-Tahanan); Obsidian notes, sourced dictionaries, grammar, examples, illustrated loci and the BashTat Net word graph | Public study applications and source data; see the generated counts |
| Immersive world | Cities, cultural halls, streets, tour buses, classrooms, markets, cafes, sports spaces, museum artifacts, memory rooms and scenic walks | Public WebXR checkpoint built on V58/V64; later local worlds expand this foundation |
| Storytelling and peace | Oral history, fictional cultural dialogues, three alternative phrasings, role-specific voices, left/right conversations and mediation with two peaceful outcomes | Public dialogue and Peace Commons foundations; expanded rooms, theatre and choice interactions in local previews |
| Language practice | Listening, meaning selection, dictation, replay, word lookup, grammar and suffix exploration, exact recording associations and progress | Public study/word tools; expanded offline Language Lab and Ecosystem Lab are local prototypes |
| Character and asset workshop | Original Blender GLB objects, PBR materials, animated residents, reusable skeletons, object inspection and spatial sound | Public V64 assets and V78 Character Studio; richer interiors, character coverage and physical interactions are being developed locally |
| Native engine experiments | Shared asset and content catalogs for Godot/OpenXR and Unity; separate engine-specific rendering/input adapters | Godot desktop runtime pilots tested locally; Unity source contracts only, not an editor/runtime release; Unreal is an exploratory option, not the primary game |

### Where we are now (December 2026)

- **Public GitHub:** the self-contained browser world includes the Natural World graphics/controller/object checkpoint, 119 catalogued Palace rooms including A Village Evening, and role-specific recorded draft dialogue. The V78 Character Studio adds two original skinned models, a canonical 22-joint skeleton and seven animation clips as an additive workshop. Public world code is not the complete private V81 world.
- **Local development (V81 Studio Voices):** 143 catalog entries (31 detailed rooms and 112 legacy rooms), 24 three-artifact memory quests, expanded memory rooms and interiors, day/night lighting, regional journeys, bus guides, quiet exploration, adjustable graphics and separate desktop/PS4/VR input profiles. The local character workshop carries forward the 22-joint standard and optional compatible 26-joint helper rig. The latest preview passed desktop browser and offline re-opening checks; it is not a public release.
- **Local learning lab:** a source-backed five-language corpus, exact recording lookup, dialogue listening and grammar exploration are connected to the world. Statistical tokenization helps find word pieces and candidate suffixes; dictionaries and reviewed linguistic sources determine meaning. Tokenizers do not invent translations or establish correctness.
- **Voices:** the public Studio Voices package contains 516 non-commercial draft clips, including the proposed Letter Home script recordings, staged separately from runtime integration. Local V81 installs only an allowlisted, technically verified subset for preview, with optional quieter English and opt-in unreviewed bus speech. A separate caption-first public narrator and generic voice guard are in development; they are not merged runtime features at this checkpoint.
- **Story walks (in the public world's Palace rooms):** [The Two Brothers and the Sky](recordings/story-walks/README.md), a walk with two guides, Colin and Mason, where the Sun, the Moon and Venus talk to you, and three short scenes in Bashkort and Tatar. Every line has English; the Bashkort and Tatar lines still need a native check.
- **Device status:** desktop Chromium and offline cache tests have been run; physical Quest 2 and DualShock 4 playtesting, sustained headset performance, pronunciation review and complete runtime regression across all new rooms remain open. A native Godot test is not proof of a working physical headset.

### Design principles and development direction

1. **Learn by association:** authentic source material, culturally grounded imagery, inspectable objects, repeatable stories and a return path from practice into the world.
2. **Make rooms feel lived in:** varied clothing and characters, natural motion, materials, indoor lighting, ambient and directional sound, accessible controls and careful performance on modest hardware.
3. **Build peace through participation:** listen to different perspectives, choose when to intervene, and explore different paths toward mutual understanding. All fictional dialogue and language drafts need appropriate review.
4. **Keep assets reusable:** shared stable IDs for places, words, characters and audio; original Blender assets; engine-neutral content, separate WebXR, Godot and Unity adapters.
5. **Protect privacy and offline access:** public and personal editions stay distinct. Personal narrator recordings and voice clones are private, never published or assigned to NPCs; only a separately designed, authorized generic narrator belongs in the public edition. Audio rights, review status, exact text and provenance remain explicit. No API keys or private media are committed.
6. **Release carefully:** small development batches, preserved prior builds, versioned offline caches and progress transfer, automated checks plus real playtests. Publish public-safe checkpoints approximately every three versions after review. The longer-term aim is a coherent version 1.0, not a promise that all experiments are finished.

---

## The idea

1. **Place first, word second.** A word sticks better when it has somewhere to live. You walk a real or imagined place, and each stop holds a few words, a picture and a short scene.
2. **Two words, one picture.** A station has seven pictures with two words each: fourteen words you can see. The scene is chosen so that the picture *is* the reminder.
3. **Cousins side by side.** Bashkir, Tatar and Turkish are related. "Water" is **һыу** in Bashkir, **су** in Tatar and **su** in Turkish. Learning one gives you a head start in the next, so the app keeps them next to each other, with Russian beside them as the language they share a country or a history with.
4. **Gentle practice.** Review rests longer each time you remember (1, 2, 4, 8, then 16 days). A finished station lights a lantern, and lanterns never go out. There are no streaks to lose.
5. **Peace is the last word.** Any thread about war or conquest ends on a peace word, and the last room of a Perch comes home to тыныслыҡ, тынычлык or barış.
6. **Honest about certainty.** New walk words need two dictionaries that agree, and no teacher has checked them all. What is unchecked is marked. See [What is not certain yet](#what-is-not-certain-yet).
7. **Offline first.** No CDN, no account, no cloud needed to study. It should work behind a VPN and on an old laptop.

The reasons behind the technical choices are in [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Repository layout

```
BashTat-Palace/
├── README.md                  this file
├── ARCHITECTURE.md            how it is built, and why it is built that way
├── AGENTS.md                  short guide for coding agents (Codex, Claude Code): layout, checks, rules
├── BashTat.bat                start here on Windows: the app at http://localhost:8600
├── *.bat, make_shortcuts.ps1  Windows helpers: record, paint, hunt texts, import words, push, captions
├── streamlit_app.py           starts app/app.py (the same file on a laptop and on Streamlit Cloud)
├── palaces.json               the manifest: which palaces exist and where they came from
├── palaces/                   each language's source material, clips and pictures
│   ├── bashkir/               the imported Bashkir app (kept as it came), clips in app/audio_bak
│   ├── tatar/                 the Obsidian Tatar Vault, tools/vault.py, clips in audio_tat
│   ├── turkish/               the Obsidian Türkiye Vault, clips in audio_tr
│   └── russian/               the shared walks: words.tsv, perches.json, source notes, clips in audio_rus
├── app/                       the Streamlit app and the data every version reads
│   ├── app.py, modules/       the Streamlit rooms
│   ├── vr-soundscape/         the VR preview for Quest: walk-in rooms whose words speak (see its README)
│   └── data/
│       ├── bashkir/ tatar/ turkish/ russian/   words, loci, Perches, dictionary, sentences (mostly generated)
│       ├── shared/            Peace Gate, Peace atlas, word endings, practice lists, the mind map plan
│       ├── paint/             picture prompts and hand-written scenes
│       └── net/, world/       Tatar–Bashkir twins; TV channels and media found
├── explorer/                  the browser app: index.html, app.js, style.css, data.js (generated), offline map
├── web/                       bashtat.html (the whole app in one file) and net.html (graph viewer), both generated
├── net/                       BashTat Net: the graph as JSON and as Cypher for Neo4j
├── corpus/                    texts you bring in: open/ is shared, private/ never leaves the PC
├── inbox/                     the word inbox (one TSV per language)
├── playlists/                 TV channel lists for VLC
├── docs/                      plans, the Perch recipe, the verb engine notes, mind-maps.html
├── tools/                     builders, checks, voices, painter, live captions (see Editing and rebuilding)
├── tests/                     unit tests for the tools, the data, the engines and every Streamlit room
└── .github/workflows/         health.yml and tests.yml, run on every push and pull request
```

---

## Quick start

### Windows

1. Install **Python 3** from [python.org](https://www.python.org/downloads/) and tick *Add Python to PATH*.
2. Download or clone this repository.
3. Double-click **`BashTat.bat`**. It starts a small server on your computer only and opens http://localhost:8600/explorer/index.html. Keep its window open while you study.
4. Optional: run **`make_shortcuts.ps1`** once for Desktop shortcuts, or **`run_app.bat`** for the Streamlit version (it installs what it needs the first time).

### macOS or Linux

```sh
python3 tools/serve.py               # the browser app on this computer
pip install -r requirements.txt      # only for the Streamlit version
streamlit run streamlit_app.py
```

### No Python at all

Open **`web/bashtat.html`** in any browser. It is the whole app in one file; next to the repository folder it also finds the recorded clips.

### Your first ten minutes

1. Pick a Mind at the top: 🦅 Bashkort, 🕌 Tatar, 🌹 Turkish or 🌲 Russian.
2. Open **🗺️ Palace**, choose a place and look at its seven pictures. Press ▶ to hear each word.
3. Say the words before you look, then press the button that lights the station's lantern.
4. Open **🔄 Review** the next day. It brings back only what is ready.

### Moving your progress

Progress stays in your own browser. **⚙️ Settings** saves it as one JSON file and loads it on another computer.

---

## The four Minds

| | 🦅 Bashkort Mind | 🕌 Tatar Mind | 🌹 Turkish Mind (Gül) | 🌲 Russian Mind |
|---|---|---|---|---|
| **Its walk** | Ufa to the upper Ağiҙel | Kazan and themed wings | İstanbul to Sinop | the shared walks |
| **Master copy** | imported palace + `tools/bashkir_new_stations.json` | Obsidian Tatar Vault | Obsidian Türkiye Vault | `palaces/russian/words.tsv` (walks), `palaces/russian/books.json` (own loci) |
| **Rooms of its own** | Golden Light, Ural-Batyr, Four Birds, Alphabet, Sentence Builder, Cultural Context, 🧩 Verb Sheet and more | Verb Lab, Grammar, Сәлам course, Lectures & Books | Verb Sheet, Şiir ve Şarkı | none yet |
| **Voice** | Meta MMS Bashkir | Meta MMS Tatar | Meta MMS Turkish | Meta MMS Russian |
| **More detail** | [palaces/bashkir](palaces/bashkir/README.md) | [palaces/tatar](palaces/tatar/README.md) | [palaces/turkish](palaces/turkish/README.md) | [palaces/russian](palaces/russian/README.md) |

### 🦅 Bashkort Mind

Eleven loci, each with one station. Six of them also have Perches, 19 in all:

| # | Locus | What it is |
|---:|---|---|
| 1 | **Өфө** (Ufa) | Eagle's Perch, the capital |
| 2 | **Ике Фонтан** | Meeting of Waters |
| 3 | **Өс шихан** | the lone hills Toratau, Yuraktau and Kushtau |
| 4 | **Шүлгәнташ** (Shulgan-Tash) | Crow's Archive, the painted cave |
| 5 | **Ямантау** (Yamantau) | Anqa's Ascent, the high mountain |
| 6 | **Белорет** (Beloretsk) | Ringdove's Forge |
| 7 | **Ете Ҡыҙ** | Seven Sisters in the Sky |
| 8 | **Бижбуляк** (Bizhbulyak) | Ringdove's Hearth |
| 9 | **Сермән** (Sermenevo) | The Morning Meadow: a hollow stem learns to sing |
| 10 | **Иҫке Собханғол** (Starosubkhangulovo) | The Honey Tree: a climb to a wild-bee hive |
| 11 | **Нөгөш** (Nugush) | The August Shore: a day by the lake |

Stations 9 to 11 (2026-12-23) are the first of the owner's 26 picks along the Ağiҙel. They live in `tools/bashkir_new_stations.json`, so the imported palace stays exactly as it came. The builder stops if a word is missing from the cross-checked bank, is already in the palace, or a place lists fewer than two sources. The walks are imagined; the place facts are kept to what the sources say.

**Two kinds of Bashkir.** The app teaches the written standard. The Bashkir spoken in the west and north-west sounds closer to Tatar; those forms are not in the app yet.

**About the word cards.** Search and Review count a word once per language even when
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

### 🕌 Tatar Mind

Fourteen wings: Landmarks, Civic places, People, Emotion, Cities & water, Body, Direction, Time, Grammar, Health, Nature, Family, Use cases and Description. The master copy is the Obsidian **Tatar Vault** (`palaces/tatar/Tatar Vault`, start at *00 Учак*).

The [Tatar builder](tools/build_tatar_mind.py) places 63 previously unassigned
Vault words and promotes 27 existing Grammar expressions to study cards.
Question Corner, Connector Corner and Question Words now have 5, 12 and 13 cards.
The two bound suffix pairs stay under “Say it here.” Another 194 previously
unplaced words now have [21 short scenes](tools/tatar_study_stations.json)
within the existing wings. Try **Use cases → The kitchen pantry**,
**Description → Open wardrobe**, or **Direction → On the platform**.
These are practice scenes, not new geographic claims. They reuse the Vault's
meanings and audio and leave earlier station numbers and review keys intact.

### 🌹 Turkish Mind (Gül)

İstanbul → Kocaeli → Düzce → Bursa → Troy → İzmir → Konya → Ankara → Batman → Ağrı Dağı → Trabzon → Kazan → Sinop. **Kazan** is the bridge to Tatar Mind, and **Sinop**, the harbour of peace, is where the walk ends on *gül* (rose).

The master copy is the Obsidian **Türkiye Vault** (`palaces/turkish/Türkiye Vault/`, start at *00 Gül*). Edit it, then double-click `build_turkish.bat`, or run `python tools/turkish_vault.py build` and `python tools/build_turkish_mind.py`. The plan for its next rooms is in [docs/turkish-plan.md](docs/turkish-plan.md).

### 🌲 Russian Mind

The newest Mind. It has two loci of its own, the three shared walks, its own dictionary and its own review queue.

- 📚 **Книжная полка (The Bookshelf):** nine stations for science-fiction books by Arkady and Boris Strugatsky and A. Poleshchuk, from *Пикник на обочине* to *Тайна Гомера*.
- 🌸 **Чеховский сад (Chekhov's Garden):** nine stations for Chekhov's stories, from *Студент* to *Три года*.

Under each book word the card shows its Bashkir, Tatar and Turkish partners, with ▶ to hear them; ° means one source so far ([list and sources](palaces/russian/book_companions.tsv)). 30 of the 252 words have no partner yet.

Each station has a short story in Russian and English, seven Perches and fourteen upper-level words with their stress marks. **One example:** at *Пикник на обочине*, the Path room shows a hand throwing a metal nut with a white ribbon over tall grass, to see if the way is safe. Two words live in it: **га́йка** (nut) and **осторо́жность** (caution). The last room always ends on something hopeful. The stories, scenes and word lists are our own, with no text from the books and no endings given away. Edit the master file `palaces/russian/books.json`, then run `python tools/build_russian_loci.py`.

All 144 scenes are painted and every word and story is recorded. In the three shared walks each word comes with its Bashkir, Tatar and Turkish partner, so they are the easiest place to compare all four.

---

## The memory palace

A **palace** is one language's whole walk. Inside it:

```
palace  →  locus (a place)  →  station (a stop)  →  seven rooms  →  two words in each picture
                           ↘  Perch (a small real place)  →  seven rooms  →  three or four words each
```

**The seven rooms** are the same everywhere, so your feet learn the order:

| Room | Look for |
|---|---|
| 🦅 Eagle's eye | the whole place from above |
| 🚪 Gate | the way in |
| 🛤️ Path | something met on the way |
| ❤️ Heart | the main thing that happens here |
| ✋ Close-up | one object, near enough to touch |
| 👂 Listen | the sound of the place |
| 🔭 Lookout | the view back; in a Perch, a peace word |

They follow the seven stairs of Diwa ng Tahanan (I To Be … VII To Intend).

**One example.** At **Нөгөш**, the Path room shows a beaver jumping from the river bank. Two words live in it: **һикереү** (to jump) and **ҡондоҙ** (beaver). See the splash, and both come back.

### Shared illustrated walks

Three walks belong to all four Minds. Every scene carries two words, and every word is recorded in all four languages: eight recordings a picture.

| Walk | Places |
|---|---|
| 🌿 **Nature walk** | birch grove, island crossing, meadow trail, mountain spring, winter field, village orchard |
| 🏠 **Everyday life** | house, covered market, schoolroom, kitchen table, town library, street fair, holiday table |
| 🚂 **Journey across Russia** | the BRICS summit hall in Kazan (2024), Veliky Novgorod, Omsk's Vrubel art museum, Tomsk's university, the Volga in song and painting, a youth forum, Rishat Tukhvatullin's concert tour, modern stars (AY YOLA, Andrey Gubin, Rinat Rakhmatullin, USAL) and classics (Salih Saydashev, Zagir Ismagilov, Ilham Shakirov) |

The first two walks are imagined scenes. The third is about real places, and its musicians are named at the owner's request; its facts and sources are in [palaces/russian/README.md](palaces/russian/README.md).

- **Listen** plays the active Mind; **Compare voices** plays the other three.
- **Ask & answer** is a short model exchange.
- **Listen & choose** hides the text until you answer.
- **Say it first** asks you to speak before you pick. It does not use your microphone.
- You can retry only the words you missed, without changing your review schedule.

The paintings are memory cues, not guides for identifying plants or animals.

### Seven pictures at every station

Stations get the same seven rooms, one picture each, and each picture carries **two of the station's own words**: seven pictures, fourteen words. They live in `app/data/<palace>/station_rooms.json` (two words and a short scene for the painter per room) and show at the top of a station. `python tools/station_rooms.py` checks them, and `--gaps` lists stations still to do. There are none left: all 11 Bashkort, 54 Tatar and 61 Turkish stations have their seven.

To give every stop fourteen words, open words were added first: 255 Tatar (Wiktionary glosses that match the gloss of their Bashkir twin) and 244 Turkish (English and Russian Wiktionary agreeing). They are written as notes in the two vaults, and every one is recorded.

### Perches: places within a locus

A **Perch** is where the eagle lands: any real place inside a locus, and not only a town. An arena, a university, a restaurant or a market all count. You zoom in through the seven rooms. Each room has a scene to picture (👁️ what you see, 🗿 who is there, 🎬 what they do; the painter paints exactly this), three or four words with their sources, a pattern sentence ("Бында … бар.", "Монда … бар.", "Burada … var.": *There is … here*), and, where one fits, a real example sentence with its link.

| Mind | Perches | A few of them |
|---|---:|---|
| 🦅 Bashkort | 19 | the Ufa Arena, Bashkir State University, Gostiny Dvor, Һабантуй, the apiary Умарталыҡ, the World Folkloriada, the Zilim river, the Shulgan-Tash cave |
| 🕌 Tatar | 10 | the Kazan Kremlin, the Old Tatar Quarter, Tubatay, Bolgar, Sviyazhsk, the Yelabuga hillfort |
| 🌹 Turkish | 31 | landmarks, mosques, churches, a monastery, a palace and a fortress |

Facts are short, in our own words, with sources linked; `unsure` marks what a speaker should check. Coordinates are added only where a source gives them, and those places appear as gold dots on the map. Where a place has a history of conquest, its last room ends on a peace word. The recipe for writing one is in [docs/perch-recipe.md](docs/perch-recipe.md).

### Mind maps

[docs/mind-maps.html](docs/mind-maps.html) draws one map per palace of everything built (every locus with its stations and Perches and their word counts) and one of the places planned next (★ marks the owner's own picks), plus the shared walks and the river road Ağiҙel → Kama → Idel. `python tools/mind_map.py` makes it. A planned place's facts are unchecked until it is built, and then it leaves the plan.

---

## The app, room by room

The browser app is the main one: a sidebar with the Minds, the rooms, your lanterns and today's review, and the open room on the right. On a phone the sidebar folds behind ☰.

### Rooms in every Mind

| Room | What it does |
|---|---|
| 🗺️ **Palace** | The walk: loci, stations with their seven pictures, Perches, word cards with beats and ▶, and the lantern for each station |
| 🚪 **Places to play** | New in v90 (January 2027), on your computer only: *Your Street Is the Palace* (draw a street, hang seven words on it, walk it again with the words hidden), *The Railway You Can Ride*, *Two words, two places*, *The Tea Map* (230 languages, each with its source) and six talking picture books. Words come back after 1, 3, 7, 14 and 30 days. Progress and streets stay in your browser. See [app/places](app/places/README.md) and its [credits](app/places/CREDITS.md) |
| 🗣️ **Words in context** | Four columns, Bashkir, Tatar, Turkish and Russian. Search in any of them or in English. *Dictionary finds* has 24 chosen comparisons; *All* adds the shared walks. *In context* adds 12 real examples when the optional FLORES+ pack is on the PC |
| 🔊 **Audio Dictionary** | Your palace words first, then open dictionary entries, each with its source. It also finds a word hidden inside its endings (*китапларны* → *китап* "book" + plural + object); that is a guess, and is marked as one |
| 💬 **Example Sentences** \* | Real sentences with English, 75 a page, with a page box, 🎲 a random page and the ← → keys. **Occasion** buttons (greetings, food, travel, shopping, health, holidays and 8 more, `tools/occasions.py`) show one group; ▶ Play this page plays them one after another, marks the line being read, and turns into ⏹ Stop; one voice plays at a time |
| 👥 **Conversations** | Eight short talks, the same in every Mind: meeting someone, the shop, the road, snow and tea, work and family, a book for a friend, not feeling well, a guest at the feast. ▶ Play the whole talk, or be A or B: your line waits in English until you have said it. Any line can show all four languages. Lines marked ° are our own drafts, not yet read by a speaker; the others come from Tatoeba, word for word (`app/data/shared/talks.json`, recorded by `tools/record_talks.py`) |
| 🔄 **Review** | A gentle Leitner box: a card rests 1, 2, 4, 8, then 16 days. **Nine ways to practise** in rounds of ten: 🃏 cards, 🎲 mix, 👂 listen, 🎯 pick, 🖼️ which word lives in this picture, 🧱 the missing word of a real sentence, ✍️ type it (with the language's own letters), 🧩 pairs and 📇 verb forms. All but the verb forms move the same boxes. Choose the whole palace, one place, or only new, shaky or ready words; see your shaky words and how well you know each place |
| 🦅 **Perches** | A **finder** over every place with seven pictures: real places, illustrated walks and stations. Type a word (river, bread) and each card opens right at its picture; see how many Perches the other Minds have for it. Inside, zoom in room by room, ▶ let it walk for you, 🙈 cover the words, or fly on to a Perch that shares a word. Also 🌅 Perch of the day, 🎲 Surprise me and 📍 Where am I? |
| 🕸️ **Net Explorer** | The word graph: twins, themes, places and relations. 📡 *Cognate radar* shows a word's twins in all four Minds with the changed letters marked; 🔗 *Word ladder* finds the shortest chain between two words; 🧵 *Daily thread* opens one Arabic or Persian word's family each day (530 families); 🏝️ *Theme islands* walks one OCM theme word by word; 🎭 *False friends* quizzes 18 hand-checked look-alikes (Bashkir ҡала city, Turkish kale fortress) and flags them in red; 📖 *Story Net* draws each book station (our own retellings) as a graph of its seven rooms and their words, with partners in the other Minds and a shelf view of the themes books share; 👣 a breadcrumb trail takes you back. On the PC, notes you write under *## My notes* in the Obsidian copy come back into the Net with a ✎ pen mark (`net_obsidian.bat` writes them to a git-ignored my_notes.js beside the Net page; never online). 🔊 plays a word's recording inside the app |
| 🕊️ **Peace Gate** | The word for peace in Tatar, Bashkir and Turkish, with Tagalog *kapayapaan*: root, ending, a sentence, recordings and two sources |
| ☮️ **Peace atlas** | Every walk's closing peace word on one offline map, from Istanbul to Tomsk: the last peace word each walk teaches (friend, hope, dove, rose...), or the Peace Gate's word where it teaches none. All four Minds, with ▶ for each word and *Hear every closing word*. Places in `app/data/shared/peace_atlas.json`; outlines from Natural Earth by `tools/build_world_map.py` |
| 📐 **Russian Grammar** (Russian Mind) | For a learner who already speaks Russian. **Cases:** the six cases with their questions, uses and prepositions, every case of 297 nouns, and a case drill. **Adjectives:** long forms, short forms and comparative of 36 adjectives. **Verbs:** present or perfective future, past and imperative of 131 verbs, and a conjugation drill. **Aspect:** five rules with examples, aspect pairs and a drill. **Verbs of motion:** the eight pairs and twelve prefixes. **Participles:** all six kinds, and every participle of a chosen verb. **Moving stress:** nouns and verbs whose stress moves. Every form shows its stress. The tables come from Wiktionary (`tools/russian_grammar.py --src ..\open_data`, from the same `kaikki/russian.jsonl` as the dictionary); the notes and examples are hand-kept in `app/data/russian/grammar_notes.json` |
| 📈 **Your Journey** | Lanterns, days, milestones and a private reflection journal, all kept in your browser. **🧭 Rules of the walk** (Ricci's rule: the same road every time, and seven more from the old memory arts) live here only (`walkRules` in `app/data/shared/practice.json`) |
| 📺 **TV & World TV**, 📻 **Radio & podcasts** \* | Channels and shows that were found playing when last checked |
| 🧘 **Sacred Practice** \* | Breathing and silence timers, a log of thoughts, and progress you set yourself |
| 📥 **Study files** | Downloads: the one-file app, a zip with every clip, an Anki deck and a printable PDF whose QR codes play each word |
| ➕ **Add word**, 📚 **Text hunt** \* | Bring in your own words and texts (see [Windows helpers](#windows-helpers-double-click)) |
| 🎶 **Zır · songs** | Songs you learn by ear, such as textbook tracks. Keep them in `songs/private/<palace>/` (git-ignored, see [songs/README.md](songs/README.md)) with a `.txt` of the same name for the words. The room marks the palace words in each, slows a song down without changing its pitch, repeats the part you choose, and sends the sound to any output such as VB-Cable. ▶ Open my songs folder (`zir.bat`) opens the folder, so you can drag songs into Ableton, and can start the captions tool on whatever your speakers play. PC only: not in Streamlit, on GitHub or in the web copy |
| ⚙️ **Settings** | Voice speed, save, load or reset progress, choose or repaint pictures |

\* Not in the Russian Mind yet.

### Bashkort rooms

| Room | What it does |
|---|---|
| ⚔️ **Ural-Batyr Epic** | The epic in ten chapters: story, memory palace, vocabulary and meaning |
| ✨ **Golden Light** | A legacy proverb and the ten Ural-Batyr stations |
| 📚 **Four Birds** | Four ways of knowing, with a quiz and readings of Kierkegaard and Wittgenstein |
| 🔤 **Alphabet** | All 42 letters; the 9 special ones have a sound and an example |
| ✍️ **Sentence Builder** | Patterns and a sorted word bank; hears the sentence word by word and saves it as an MP3 (with BashTat.bat open) |
| 📖 **Cultural Context** | Words by culture theme, using OCM codes (the anthropologists' outline of cultural materials) |
| ⚖️ **Independence**, 🌟 **Truth Unveiled**, 📚 **The Eleven Pillars** | Twelve reasons; proverbs, a timeline and cultural facts; the ideas behind the app |
| 🗺️ **Geography** | The offline map, shared with Tatar Mind (below) |

### Tatar rooms

| Room | What it does |
|---|---|
| 🧩 **Verb Lab** | 157 verbs, 7 tenses, 6 persons, yes and no, every form in coloured pieces |
| 📚 **Grammar** | Cases, pronouns, days, numbers, comparing, linking words and sentence building |
| 📗 **Сәлам course** | All ten workbook modules (118 lessons), following the order of the Сәлам school course in our own words |
| 🎓 **Lectures & Books** | Media notes from the Tatar Vault |

**The Verb Lab in detail.**  📊 a chart of any verb, 7 tenses ×
6 persons, yes or not, every form split into coloured pieces (stem, not, tense,
person) and spoken when tapped; 🧱 build a form from tiles (one tile is a wrong-harmony
twin); ✍️ fill in all six persons; 🔍 spot the mistake (the wrong form breaks a real
rule: one stem for every ending, or the wrong vowel harmony); 🎡 the verb wheel
(spin verb, tense, person, say it, reveal); 📜 the verb list with pegs, chains and
rules, and a 🌉 Bashkir bridge line from your notes. The 157 verbs come from `tools/build_verbs.py`, which merges the vault's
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

**Verb Lab · 📇 Worksheet (the default view):** three equal columns of verb cards across a desktop screen (two on a narrow window, one on a phone; the browser app uses most of the screen width on desktop), laid out like your Master Conjugation Worksheet:
one card per verb (back-vowel verbs green, front gold, compounds plum), tense tabs on each card,
\+ affirmative / − negative columns, category chips, search, 👁 Practice (every form hidden until you
tap it) and 🖨 Print (all tenses, controls hidden). Compound verbs show the frozen part grey and the
changing verb in colour. The forms come from the one verb engine, not the worksheet's own rules.

**Grammar in detail.**  🧭 cases (a case wheel for any noun you type, with a
Russian-loanword switch; in / from / to tables and a quiz; engine `tools/tatar_cases.py` =
`explorer/cases.js`), ✍️ the
Studio's case sentences (fill the gap, with the reason), 👤 pronoun cases, 📅 days of
the week with the Bashkir bridge, 🔢 numbers, 📈 more / most, 🔗 linking words, 🧱 sentences
(the worksheet's two-chunk trainer: build-up ➜ verb, object highlighted; the quiz also asks
for the same sentence with another person, answered by the verb engine; a test checks every
verb chunk against the engine; names and places made generic for this public repo). All from
your own notes in `app/data/tatar/guide.json` (hand-kept: edit there).

**Сәлам course in detail.** The room follows the order of the Сәлам school course
(Tatarstan's Institute for Educational Development, [selam.tatar](https://selam.tatar/)),
one module at a time: word cards with beats and the Tatar voice, "Say it in a
sentence" lines, a short grammar note per lesson, and the quizzes: What do
you say? for a moment in the day, a meaning quiz, a sentence quiz (read the
whole sentence, pick what it says), 🎧 Listen (the same sentences by ear),
✏️ Fill the gap (one word is missing), and Кем or Нәрсә? (who or what?) in Module 1.
The data is hand-kept in `app/data/tatar/selam.json` (`tests/test_selam.py` checks it).
It holds **our own** word lists, sentences and situations only: the book's
text, pictures and audio stay out of this public repo, and its own audio is on
its site. Words marked unsure (the two blues, күк and зәңгәр) need a native
speaker's check. Modules 3 to 10 were compared with the Tatar dictionaries,
the vault and the example sentences where those have the word, but no native
speaker has read them yet.

| Module | Lessons | What it covers |
|---|---|---|
| 1 | 10 | first words, school, home, kin, food |
| 2 | 7 | greetings, the body, clothes, animals, weather, the day, the house |
| 3 | 13 | where things are, shops, getting around, trades, sport, lessons, games |
| 4 | 12 | countries, letters, relatives, the garden, cooking, looks, weather, habits |
| 5 | 12 | meeting people, heroes, hiking, nature, Tatarstan, guests, festivals |
| 6 | 12 | character, sport, books, music, museums, peoples, national dress, plans |
| 7 | 12 | the living world, money, shopping, the city, having fun, films, books |
| 8 | 12 | native land, the internet, inventions, fashion, health, the future |
| 9 | 12 | dreams, Tatars in the world, discoveries, ecology, travel, home, friends |
| 10.1 | 8 | the school year, character, the senses, trends, hobbies, celebrations |
| 10.2 | 8 | family, feelings, research, art, professions, small towns, holidays |

### Turkish rooms

| Room | What it does |
|---|---|
| 📇 **Verb Sheet** | A card for every verb in the vault, laid out like the Tatar worksheet: tense tabs, + / − columns, a chip per locus, search, 👁 Practice (forms hidden until tapped) and 🖨 Print |
| 🎶 **Şiir ve Şarkı** | Songs and poets: titles, words and notes, never the lyrics |

### The offline map

An offline map like Diwa ng Tahanan's Mapa:
local Leaflet 1.9.4 (`explorer/vendor/leaflet/`) and Natural Earth outlines (public domain) of
Bashkortostan, Tatarstan, their neighbours, the Volga, Kama, Agidel and other rivers and the
reservoirs, in `explorer/map/volga-map.js` (made by `tools/build_map.py` from the downloaded
Natural Earth files; see its header). No web tiles, so it works behind a VPN. Dots: the
Geography room's Bashkir cities and landmarks, and Tatarstan towns in
`app/data/tatar/places.json` (coordinates from Natural Earth populated places). The Streamlit
Geography room (Bashkort Mind) and the 🗺️ Tatarstan map room (Tatar Mind) show the same map
(`build_explorer.map_page`). `tests/test_map.py` checks every
dot lies inside its own republic and that no page asks for web tiles.

### How it looks

Warm paper background, a header band in each palace's colours (Bashkir green → blue,
Tatar red → green) with a gold stripe, pill buttons, big word cards, and a Verb Lab chart whose
first column and top row stay put when you scroll. CSS only (`explorer/style.css`), no fonts or
images to download.

---

## Three versions, one content

Everything is written once and built into three versions. New places, words, voices and pictures go into all of them. The web version leaves out some parts to stay small enough to publish.

| | 💻 PC (`BashTat.bat`) | ☁️ Streamlit | 🌐 Web (claude.ai artifact) |
|---|---|---|---|
| Stations, Perches, words, stories, pictures | ✓ | ✓ | ✓ |
| Voice clips for words, lines and Tatar verb forms | ✓ | ✓ | ✓ (smaller files) |
| Dictionary example sentences | text and recordings | text and recordings | text; browser voice |
| Sacred Practice, Radio & podcasts, TV & World TV | ✓ | ✓ | left out |
| Eleven Pillars, Study files, Independence, Truth Unveiled | ✓ | ✓ | left out |
| Words in context, Peace Gate, Peace atlas | ✓ | ✓ | ✓ |
| Tatar Grammar room, Russian Grammar room | ✓ | ✓ | ✓ |
| Add word, Text hunt | ✓ | ✓ (kept in the browser until you download) | left out |
| Zır · songs | ✓ (songs on this PC) | left out | left out |
| ▶ helper buttons that start jobs on the PC | ✓ | – | – |

- **PC:** the full app, offline. This is the version to study with.
- **🧩 Bashkort Verb Sheet:** the Tatar Verb Lab's verbs in Bashkort (113 verbs, 18 compounds, 9,492 forms), in the same card layout. `tools/bashkir_verbs.py` takes each Tatar verb's Bashkir twin (`app/data/net/twins.json`), keeps it only if a Bashkir dictionary or sentence shows it, and makes the seven tenses with Apertium's Bashkir grammar (apertium-bak, GPL-3, forms generated; setup steps in the tool). It puts right two slips the generator makes (back endings on front verbs, and эшләйм where texts write эшләйем). Fix any cell in `app/data/bashkir/verb_fixes.json`. Streamlit shows the same sheet.
- **🧱 Verb drills in Bashkort and Turkish:** the two verb sheets now have the Tatar Verb Lab's drills: *Build a form* (the part that stays, then the ending), *Fill in* (all persons of one tense, with keys for ә ҡ ҙ ...) and *Pick the form*. A form with two spellings of ё or a stray capital still counts.
- **↔️ Side by side** (Verb Sheet and Verb Lab, all three Turkic Minds): one verb in Bashkort, Tatar and Turkish, the same tense open in each, + and −. The 36 partners in `app/data/shared/verb_trios.json` were picked by hand; notes say where meanings part (Turkish *oturmak* is to sit and to live at an address).
- **🥾 Walk-through mode** (Perches): several Perches joined into one road, seen in the first person: *From a spring to the Volga* by river, *A day in town* on foot and *The railway east* in every Mind; *Ufa to the high Ural* (Bashkort), *Down the Volga, up the Kama* (Tatar), *Istanbul to Ankara* and *The Black Sea to Ararat* (Turkish). Three pictures a place or all seven, step by step or by itself with the words spoken, and a look back at the end. Roads are in `app/data/shared/perch_routes.json`.
- **🛶 The River Road** (Perches → Walk-through, every Mind): one walk down the Ағиҙел, the Kama and the Volga, eight places. The language changes as you go: Bashkort upstream, Tatar on the Kama and at Kazan and Bolgar, Russian on the wide Volga. A 🔔 marks the change, and at each bend three words stand side by side in all four languages. The order follows the map; the lines are ours (`app/data/shared/perch_routes.json`).
- **🗺️ Perch map, 🧭 Near a town, 🍂 seasons** (Perches): 63 Perches of all four Minds on one offline map, from Troy to Tomsk; the nearest ones to a town you pick, with distance and direction (your own position is never asked for); and a season filter that opens each Perch at its snow, tulip, watermelon or mushroom. Positions are in `app/data/shared/perch_pins.json`, checked against OpenStreetMap and Wikidata or Wikipedia; a scene without an address sits on its town and says so. Season words are in `app/data/shared/seasons.json`.
- **✍️ Your own Perch** (Perches): a place you know by heart, seven spots, up to two words and a line in each, with your own photo if you like. Type a word or its English and it finds the recording. It is kept in your browser only and never sent anywhere; *Save my progress* in Settings takes it along.
- **🃏 Four-language card:** the back of a Review card shows the word in the other Minds, each with its recording, whenever the word is in the illustrated walks' checked list (318 to 322 words a Mind) or a book station.
- **Even volume:** the voices were recorded at different levels, so `tools/loudness.py` measures 200 clips per language and writes `app/data/shared/loudness.json` (Tatar +9.3 dB, Turkish +4.6 dB, Russian +1.2 dB, Bashkir as recorded). The browser app, Streamlit and the web copy add that gain when a clip plays, through a limiter, so quiet languages match the loud ones. The recordings themselves are unchanged. Run it again after a big recording run.
- **Streamlit:** `streamlit_app.py` runs the same file on a laptop and on Streamlit Community Cloud. It has the older layout and the same rooms: Words in context, Tatar Grammar, Peace Gate, Peace atlas, Add word and Text hunt show the browser app's own room inside Streamlit (`browser_room()` in `app/app.py`, `window.BASHTAT_START`), so the two never drift apart. It shares the same words, clips and pictures, and stays until the owner decides to retire it.
- **One file:** `web/bashtat.html` is the browser app in a single page for any computer.

### The web version

**https://claude.ai/artifact/SphZKsrzVT8x41VDXPYuMo** is the browser app for any phone or computer. It opens for others only after the owner shares it. Its version
(`tools/artifact/VERSION`, V_1, V_1.1 ...) shows under the title. Build it with
`python3 tools/build_artifact.py` (bumps the version; `--same` keeps it; needs ffmpeg and Pillow),
then upload the folder with the artifact tool's `publish_files` (slug `d11d6b04-65ad-4720-8539-e897d5ec35fe`,
at most 256 files and 64 MiB a call, all in the default patch mode). Since V_1.15 every file but `index.html` sits in a
folder named for the version (`v1-15/`, `window.BASHTAT_BASE`), because the server will not take back a path an earlier
upload removed: upload `index.html` last. Old and new together pass 256 MiB, so the first call also removes the old version's files (`remove`). Differences from the PC app, on purpose:
- One artifact version may hold at most 256 MiB and 512 files, so clips are re-encoded from 24 to 16 kbps mono
  and packed into `audio/<palace>-NN.mp3` bundles (about 1.5 MB each, fetched the first time a ▶ needs one),
  and pictures are re-saved at JPEG quality 72 and packed into `pictures/pics-NN.json`
  (`tools/artifact/packs.js` serves both). The 🔁 alternate pictures (`.v1.jpg`) are left out.
  The build stops within 8 MiB of the size limit or past 500 files.
- Only files already in this public repo go in, and the build stops if a blocked name appears.
- PC-only parts (saving words to the inbox folder, ▶ jobs, private texts, downloads) do not work there;
  your progress stays in your own browser.
- The page starts private; the owner makes it public with Share on its page.
- Phones (V_1.3): every room fits the screen width (checked at Pixel 7 size, no sideways scrolling), Perch tables become
  stacked cards with full-width pictures, walk words sit two to a row, and buttons are at least 40 px tall on touch screens.
- Hidden on the web copy only (owner's choice 2026-12-23): Eleven Pillars, Study files, Add word, Text hunt, Zır, Independence
  and Truth Unveiled (`HIDE` in `tools/build_artifact.py`). Since V_1.10 also Sacred Practice, Radio & podcasts and
  TV & World TV, whose lists are emptied in the web `data.js` (owner's choice, to leave room for more stations).
- Since V_1.11 the web copy also leaves out the recordings of the dictionary's example sentences (Tatoeba as well as
  the long FLORES+ news lines), unless a walk, station or Perch also says the line. The sentences still show and
  ▶ uses the browser's voice; the PC app and Streamlit keep every recording (owner's choice, 2026-12-23).
- Since V_1.14 every clip a walk, station or Perch says always goes in, and the other recordings (mostly the open
  dictionaries: Turkish alone has 46,000) share the space that is left equally between the four languages, most-used
  words first (counted in each language's example sentences; `share_out()` in `tools/build_artifact.py`). The build
  prints how many fit, e.g. Turkish 16,275 of 45,098 at V_1.14. A word left out plays with the browser's voice
  (owner's choice 2026-12-23: "fit what you can and what is reasonable for each of the four languages").
- For visitors (V_1.9): the web copy opens with a short 👋 welcome (what BashTat is, how to walk a place, live counts),
  closed with one button and brought back from Settings. Settings there leaves out the PC picture and ▶ helper tools
  (`window.BASHTAT_WEB`).

---

## Words and where they come from

The rule for new walk words: **a word goes in only when two independent sources agree**. The big open dictionary is wider and less checked: each entry shows its one source.

### The Russian–Bashkir word bank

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

### The open dictionary and sentences

The 🔊 Audio Dictionary and 💬 Example Sentences rooms show these. **Example sentences come 75 a page** (browser and Streamlit): ⏮ first, ‹ back, a page box to type any page, next ›, ⏭ last and 🎲 a random page; in the browser the ← → keys flip pages too, and "💬 Jump to the sentences" skips the dictionary list. A search shows your palace words first, then open dictionary entries and example sentences, each with its source, and a 🔊 that plays the recording when there is one. The entries come from `app/data/<palace>/lexicon.json` and `examples.json`, made on the laptop by `tools/import_open.py` from sources whose licences allow a public repo:

| Source | What | Licence |
|---|---|---|
| Google SMOL / GATITOS | about 4,000 English to Bashkir words and phrases | CC BY 4.0 |
| Wiktionary via kaikki.org | Bashkir, Tatar and Turkish entries with part of speech | CC BY-SA 4.0 |
| Tatoeba | Bashkir, Tatar and Turkish sentences with English translations (each links back) | CC BY 2.0 FR |
| FLORES+ (gated: accept its terms on Hugging Face once) | 1,635 Bashkir and 1,643 Tatar sentences (dev + devtest), the same line in Bashkir, Tatar and English; each shows its twin. Peace first: news lines about killing, bombs or war are left out (`calm()` in the import) | CC BY-SA 4.0 |

**Russian** (23 December 2026): `open_data/kaikki/russian.jsonl` (Wiktionary's Russian dictionary with English meanings, about 950 MB from kaikki.org) gives about 52,000 headwords, not their inflected forms. Each one shows its stress, gender and genitive for nouns (*рука́ · f · gen. руки́*), and its aspect partner for verbs (*зна́ть · impf ⇄ узна́ть*, *сказа́ть · pf ⇄ говори́ть*). Coarse, archaic and rare senses are left out. Wiktionary's own made-up usage examples with English become Russian example sentences. Quotations from books are left out. Tatoeba (`rus_sentences.tsv` with its own `rus-eng_links.tsv`) adds 9,000 everyday sentences: up to six for each palace word, found in any of its forms (*книгу* for *книга*), and only calm ones. FLORES+ (`rus_Cyrl`, with its Tatar twin) is added when present. Build one palace without touching the others with `python tools/import_open.py --src ..\open_data --only russian`. Streamlit's Audio Dictionary now searches the open dictionary too, for every palace.

Download them into a folder outside the repo (`open_data/smol/en_ba.jsonl`, `open_data/kaikki/{bashkir,tatar}.jsonl`, `open_data/tatoeba/{bak,tat,eng}_sentences.tsv` + `links.csv`, `open_data/flores/{dev,devtest}/{bak_Cyrl,tat_Cyrl,eng_Latn}.jsonl`), then run `python tools/import_open.py --src ..\open_data`. A missing file is skipped. Copyrighted corpora (news collections, books, dictionaries) are never imported: they stay on the laptop. Meanings from open sources are not yet checked by a teacher, and the page says so.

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

---

## Voices and recordings

Every 🔊 looks for a real recording of that exact text first. Only a text with no recording falls back to the browser's own voice.

| Mind | Voice (offline, on the PC) | Recorder |
|---|---|---|
| Bashkort | `facebook/mms-tts-bak` | `tools/bashkir_voice/rerecord_bak.py` |
| Tatar | `facebook/mms-tts-tat` | `tools/tatar_voice/make_audio_tat.py` |
| Turkish | `facebook/mms-tts-tur` | `tools/turkish_voice/make_audio_tr.py`; **everything is recorded (2026-12-23): the palace, all 46,317 open-dictionary words and all 13,760 example sentences**, 60,300 clips. Numbers are spelled out first, sentences longer than 25 words go last, and codes such as H5N1 or 4x4 are spoken as words. Recording again: `record_turkish_batches.bat` (saves, commits and pushes every 600, goes on where it stopped); `--all --no-sentences` does the dictionary only, and `--all --from-end` the sentences from the back, so two machines can meet in the middle |
| Russian | `facebook/mms-tts-rus` | `tools/nature_media.py` for the walk and book words; `tools/russian_voice/make_audio_rus.py` for the sentences; `tools/russian_voice/record_open.py` (the 2,000 most common) and `record_russian_batches.bat --what words` (the rest, listed in `dictionary_words.txt`) for dictionary words. **All 14,027 example sentences and 50,400 of the 50,589 dictionary entries are recorded, phrases included (2026-12-24).** Not recorded: mostly abbreviations in capitals (this voice cannot spell them) and word endings. The voice picks the stress itself, so some words may be stressed wrongly; nobody has listened to them all. "Common" is counted in our own example sentences with Wiktionary's inflection tables, so *книгу* counts for *книга* (`common_words.txt`): an estimate, not a frequency dictionary |

**These are computer voices, not people.** They are good for rhythm and most sounds, and weaker on ң and ҙ (below).

**Finding and fixing badly said clips.** The voices learned from whole sentences, so a word of two or three letters said alone often came out as another sound (*ров* was heard as "yakh"). `tools/listen_check.py` plays every clip to a speech model and scores how well it matches its text (kept in `audio_check/`; it cannot hear wrong stress). `tools/retake.py` says a low-scoring word again inside a short sentence (*слово ров говорят*), cuts the word out where the voice itself says it starts and ends, and keeps the best of up to eight takes. New takes wait in `retakes/` until `--apply`. On 24 December 2026 all Russian, Bashkir and Tatar words were checked (about 9 in 10 were fine) and the 2,543 worst clips replaced. On 26 December another 4,550 followed (Russian 2,924, Tatar 711, Turkish 657, Bashkir 258); The last 1,010 came the same day (Turkish 711, Russian 213, Bashkir 86), so every single word in the four languages has now been checked and 8,103 clips replaced; ten Turkish words got no better take and keep their old clip. On 28 December the check of all 53,221 phrases and sentences was finished too: 242 scored below -3 and still wait for a person to listen.

**Three house rules for every voice.** *Crisp endings:* a single word is spoken in beats (рәх-мәт), the line closes with a stop, and 0.3 s of silence follows, because these voices tend to swallow the last sound. *Russian voice:* single letters, Russian loanwords and texts with ц щ ё ъ are read by the Russian voice. *Numbers in words:* these voices have no digits and skip them, so `tools/say_numbers.py` spells every number out first in the clip's own language: `1453 елда` becomes *мең дүрт йөз илле өченче елда* (a year is an ordinal), `10нан` becomes *уннан*, `8:30` becomes *сигез утыз*. Run a recorder with `--numbers` to redo clips made before this rule; `tests/test_say_numbers.py` fails if any clip still skips one.

### What is recorded (2026-12-23)

| Mind | Walks and rooms | Verbs | Grammar | Dictionary | Example sentences |
|---|---|---|---|---|---|
| Bashkort | all | – | – | 6,150 of 6,153 | all 1,721 |
| Tatar | all | all 12,080 forms | all 1,237 | 3,732 of 3,739 | all 8,463 |
| Turkish | all | all sheets | – | mostly not yet | in progress on the PC |
| Russian | all | – | – | – | – |

Check it yourself with `python tools/audio_gaps.py` (Bashkir and Tatar) and `python tools/turkish_voice/make_audio_tr.py --list` (add `--all` for the dictionary and sentences). `audio_gaps.py` does not know the Turkish clips, so ignore its Turkish rows.

### Record the gaps yourself

Double-click **`record_audio.bat`** (or the Desktop shortcut "BashTat record audio" after running `make_shortcuts.ps1` again). It shows what is missing, asks 1 (the gaps, about 4 hours) or 2 (the Dictionary and sentences too, overnight), and uses only the voices already on the PC (`HF_HUB_OFFLINE=1`). To stop at a good point, double-click **`stop_recording.bat`**: it pauses at the next save, every 100 clips (1-3 minutes). Closing the window is safe too: a clip is only counted once both the mp3 and its line in `index.json` exist, so anything half-done is made again next time. At the end it rebuilds the browser page so the new clips play there, and shows the table again. To put the clips on GitHub, double-click **`push_recordings.bat`** ("BashTat push recordings"): it fetches main, copies only the clips main does not have yet into a fresh copy (merging the two `index.json` files), rebuilds the browser page, runs the checks, pushes a new `recordings-<date>-<time>` branch and opens GitHub's "create pull request" page.

For the shared walks, `nature_media.bat` fills missing clips *and* pictures, and `stop_nature.bat` pauses it (`python tools/nature_media.py --list` only counts). Run one media job at a time.

<details>
<summary>How the Tatar and Bashkir recorders work</summary>

`tools/tatar_voice/make_audio_tat.py` records every Tatar text in Tatar Mind (957 words, verbs, lines, drills) with Meta's MMS Tatar voice, swapping ө ң җ һ to the letters that voice knows (μ њ ђ ћ). It runs on the PC in chunks of 500, pushes each chunk to the project branch (never `main`) with `--push`, pauses at a `STOP` file in `palaces/tatar/audio_tat/`, and stops after 3 hours. Two rules from you are built in: **Russian voice** (facebook/mms-tts-rus, the received pronunciation) for single letters, Russian loanwords listed in `tools/tatar_voice/russian_voice.txt` (edit it by ear) and texts with ц щ ё ъ; and **crisp endings**: a single word is spoken in beats (рәх-мәт), each line closes with a stop, and every clip gets 0.3 s of silence after it, because MMS voices tend to swallow the last sound. `--no-crisp` and `--no-russian` turn them off for comparison. Clips land in `palaces/tatar/audio_tat/`; the app and the offline page play them as soon as they exist. Check the hard letters by ear on `palaces/tatar/audio_tat/letters.html`. Since 14 December 2026 it also records the **Grammar guide's Tatar strings** (Bashkir bridge notes, English and suffix patterns left out; the guide's Russian loans get the Russian voice) and the **Worksheet verb forms**: present, past and future, yes and no, all six persons, for the first 60 Worksheet verbs (`--verbs N`, `--verbs 0` for none). The clip text is made by the same verb engine as the Worksheet, so every 🔊 there finds its clip.

`tools/bashkir_voice/rerecord_bak.py` re-records the 1,475 Bashkir palace clips with the two rules the Tatar clips already follow: **crisp endings** (a single word in beats, ба-тыр, plus 0.3 s of silence so the last sound is heard) and the **Russian voice** for single letters, the loans in `tools/bashkir_voice/russian_voice.txt` and texts with ц щ ё ъ. Same texts and file names as before, so every page plays the new clips at once. It runs on the laptop in chunks of 250, skips clips already marked `"crisp": true`, and pauses at a `STOP` file in `palaces/bashkir/app/audio_bak/`.

</details>

### Fixing ң and ҙ

The Meta MMS voices often blur **ң** (the "ng" of *sing*) and **ҙ** (the "th" of *this*); the fine-tuned Tatar voice's model card says a native speaker rarely heard the right sound from MMS. Recording the same text again with the same voice gives the same clip, so **`fix_letters.bat`** ("BashTat fix letters") tries real fixes and lets your ear choose:

| Letter | Fixes to compare |
|---|---|
| Tatar ң (5,603 clips) | `now` (keep) · `fine` (fine-tuned voice [Kiraminev/mms-tts-tat-tatartts-120m](https://huggingface.co/Kiraminev/mms-tts-tat-tatartts-120m), CC BY-NC 4.0, a one-time 145 MB download) · `ng` (spelled нг) · `slow` (25% slower) |
| Bashkir ң (1,511) | `now` · `ng` · `slow` |
| Bashkir ҙ (2,269) | `now` · `z` (spelled з) · `slow` |

Choose 1: it makes about 80 test clips and opens `palaces/letter_test/index.html` (local only), one row per word and one column per fix; then you type your pick for each letter, and it re-records every clip with that letter (about 8,400 clips, 6-8 hours offline, single words first). Stop with `stop_recording.bat`; choose 2 later to carry on (a clip whose `index.json` entry already has the same `"fix"` is skipped). Then `push_recordings.bat` puts the changed clips on GitHub. Engine: `tools/letter_fix.py` (`count | download | test | choose | record`).

---

## Pictures

Every room has a painted scene, made offline by **SD-Turbo** on the PC's NVIDIA graphics card when it has one, otherwise on its processor (about a minute each) from a prompt in `app/data/paint/prompts.json`. A prompt names the land and the room's scene. Landmark stations use a hand-written scene from `station_scenes.json`, so the Blue Mosque is painted as a mosque with six minarets, not as its colour words.

- **Paint what is missing:** `paint_all.bat` (add `--palace russian` or `--only russian-book_` to paint one part, so two PCs can share the work). A live gallery opens in your browser and shows each picture as it is finished.
- **Finer detail:** `paint_all.bat --passes 3` redraws each picture gently twice more and shows the third, which is bigger (768 px). It tidies faces, eyes and hands, but it can't add something the first pass left out: for that, repaint with a clearer prompt. All three versions are kept.
- **Repaint one:** `paint.bat`, or ⚙️ Settings → Pictures with a note such as "six minarets, blue tiles inside". Old versions are kept, and you choose which one shows.
- **Look before you keep.** The painter makes mistakes: it has drawn church spires in Bashkort villages and left out the very thing a word needs. New pictures are looked over by eye, checked against their two words and against the culture, and repainted when they miss.
- Prompts are cut at about 55 words, because the offline painter reads no further.

Working offline, the painter and useful models: [docs/offline-and-huggingface.md](docs/offline-and-huggingface.md).

Building on two laptops, and which one does what: [docs/two-laptops.md](docs/two-laptops.md).

Setting up a new computer or phone in under an hour, with Claude, ChatGPT, Obsidian, ElevenLabs, Hermes and Docker: [docs/new-device-setup.md](docs/new-device-setup.md).

Talking to Claude Code from Telegram, and sharing a change with a commit, a push and a pull request: [docs/telegram-claude-bot.md](docs/telegram-claude-bot.md).

The same guide explains how to restart the bot, and how knowledge reaches the separate Hermes bot:
**(Claude + ChatGPT) → you check it → Hermes**. The three do not share a memory, so a short note that you
have read carries it across.

---

## BashTat Net: the word graph

**One example first.** "Coffee" is *ҡәһүә* in Bashkir, *каһвә* in Tatar, *kahve* in Turkish and *кофе* in Russian. In a word list those are four rows. In the graph they are four dots with lines to a fifth: Arabic **قهوة** (*qahwa*). Learn that one picture and you have four words.

A **graph** is just that: dots (words, places, themes) and lines (how two of them belong together). The palace is for *remembering* a word, one step after another. The graph is for *understanding* it: where it came from and who its cousins are.

`python3 tools/build_net.py` turns the four palaces into one offline graph: `net/bashtat_net.json` (the master), `net/bashtat_net.cypher` (the same graph for Neo4j, optional) and `web/net.html` (a one-file viewer that needs no internet). Its size is in [At a glance](#at-a-glance). It holds:

- every palace word, with its station and locus;
- every **Perch** (🦅 small place) with its locus, and the words of its seven zoom rooms (edge `perch`, with the room), plus the words you added through the word inbox (`my_words.json`, marked `mine`, with their twins);
- Tatar–Bashkir and Turkish–Tatar **twins** from Apertium, always `verified: false`;
- **OCM themes**, the shared floor. Of the palace words, 494 of 616 Bashkir, 895 of 905 Tatar, 1038 of 1038 Turkish and 539 of 539 Russian have one. Bashkir themes come first from the palace itself; the other words inherit them from a twin, a sourced partner or the same English gloss, and last from their station or perch. Those place themes are hand-kept in `net/station_ocm.json` and are a guess about the room, not about each word. Every link says which way it came.
- the BashkortNet relations (ISA, HAS_PART …);
- the **Russian** words of the shared walks, each joined to its Bashkir, Tatar and Turkish word, and the words of the 18 book stations, joined to the partners in `palaces/russian/book_companions.tsv` (edge `translation`, with the dictionaries that name the pair; `verified: true` when at least two do);
- **word origins** (edge `origin`, 5,494 links), from Wiktionary etymologies (kaikki.org, CC BY-SA 4.0), made by `python3 tools/etymology.py --src <folder with kaikki/>` into `app/data/net/etymology.json`. They are the **Arabic**, **Persian** and **Ottoman** words behind Bashkir, Tatar and Turkish words, the **Proto-Turkic** roots that make cousins of *баш*, *баш* and *baş* ("head"), Russian loans into Bashkir and Tatar (*автобус*), and the Turkic, Arabic and Persian words behind Russian ones (*карман*, *стакан*, *магазин*, *чемодан*). An origin is kept when its word is in a palace, or when it joins words from two of our languages, so each one is a bridge. It comes from one source, so it is always `verified: false` (shown as "unchecked");
- **cousins** (edge `cognate`, 599 links): the same old word alive in two Minds, such as Bashkir *дуҫ* and Tatar *дус* ("friend"), also from Wiktionary and unchecked;
- **old roots of Russian**: 347 of the 539 Russian palace words have a history, 287 of them Slavic. *Окно* ("window") goes back to Proto-Slavic *okъno*, from the word for "eye". Greek, Latin, French and German loans are there too. These are kept for palace words only, because almost every Russian word has a Slavic ancestor;
- **aspect partners** (edge `aspect`): a Russian imperfective verb and its perfective, *писать* → *написать*;
- **roots** shared across the Minds, hand-kept with sources in `net/roots.json`. The first is **S-L-M** (peace): *сәлам*, *сәләм*, *selam*, *selamet* and Tagalog *salamat*, with Malay *selam* ("dive") recorded as a false twin.

**Look-alikes are the trap.** Turkish *yazın* means both "literature" and "in summer", and only one of them comes from the old word for summer. So a palace word gets a history only when the meanings share an English word. That leaves out some true histories, which is better than letting a wrong one in. Wiktionary's own doubts ("perhaps from …") are not marked.

In the app it sits at the top of **🕸️ BashkortNet / TatarNet / TürkNet / RusNet Explorer** and opens on the Mind you are in, with a button for each of the others, with downloads for all three files. CI checks that the files match the palaces (`--check`), and `tests/test_net.py` checks the graph has no broken links, every twin is unverified and every inherited theme says where it came from. See `net/README.md`.

### Neo4j, Obsidian or the viewer: which to use

The same graph comes in three forms, because each is good at a different job.

| | Good for | How |
|---|---|---|
| 🌐 `web/net.html` | a quick look: search a word, click through its neighbours | open the file, nothing to install |
| 🔷 **Neo4j** (offline, Neo4j Desktop) | questions about the **whole** network: every word from one Arabic or Proto-Turkic root in four languages, the shortest path between two words, which stations hold the most borrowed words | paste `net/bashtat_net.cypher` into Neo4j Browser, then ask in Cypher (examples below) |
| 🟣 **Obsidian** | **reading and writing**: one note per word, with backlinks, the local graph around a note, and your own notes beside the links | double-click `net_obsidian.bat` (or `python3 tools/net_obsidian.py`), then in Obsidian choose *Open folder as vault* on `obsidian/BashTat Net` |

Neo4j is a database: it answers questions across thousands of links at once. Obsidian is a notebook whose links happen to form a graph: it is the best place to *think* about one word and write down what you notice, as in Diwa ng Tahanan's vault. The Obsidian copy is generated (git-ignored), with folders `Words/<Language>`, `Origins/<Language>`, `Places`, `Themes` and `Roots`, and tags such as `#lang/ar` and `#kind/origin`, so *Graph view › Groups* can colour Arabic, Persian or Proto-Turkic origins. Run it again after the Net grows: whatever you write under **## My notes** in a note is kept. `--only origins` makes a smaller vault of just the origin bridges, and `--only palace` just your palace words and what they touch.

**Seven graphs are already drawn** in the Obsidian vault, as canvases in `Graphs/`: Peace, The Arabic bridge, The Persian bridge, Old Turkic cousins, Russian words from the East, Old Slavic roots, and One meaning, four Minds. Open `00 BashTat Net` and click one. In Streamlit, the Net Explorer room makes the same vault as a .zip.

To load Neo4j faster than pasting: `cypher-shell -u neo4j -p <your password> -f net/bashtat_net.cypher`.

**Cypher** draws what it looks for: `(w:Word)-[:ORIGIN]->(o:Etymon {lang: 'ar'})` reads "a word with an ORIGIN line to an Arabic word". Eleven questions are ready to paste in [net/queries.cypher](net/queries.cypher), such as *which Arabic words live in three of our languages?* and *where is the net weakest?* Three more:

```cypher
// every word, in any Mind, that comes from one Arabic word (here صلوات, prayers)
MATCH (w:Word)-[:ORIGIN]->(o:Etymon {id: 'ar:صلوات'}) RETURN w.lang, w.text;
// the Proto-Turkic roots that join the most of our words
MATCH (w:Word)-[:ORIGIN]->(o:Etymon {lang: 'trk-pro'}) RETURN o.text, o.gloss, count(w) AS n ORDER BY n DESC LIMIT 20;
// how a Bashkir word reaches a Turkish one
MATCH p = shortestPath((a:Node {id: 'ba:тыныслыҡ'})-[*..6]-(b:Node {id: 'tr:barış'})) RETURN p;
```

### Tatar and Bashkir twins

`app/data/net/twins.json` holds about 26,000 Tatar–Bashkir word pairs from the Apertium Tatar–Bashkir dictionary (GPL-3.0, [apertium-tat-bak](https://github.com/apertium/apertium-tat-bak)), made by `python tools/build_twins.py --dix apertium-tat-bak.tat-bak.dix`. Names and abbreviations are left out. The 📖 Dictionary uses them to even out the two palaces: a word that has no English meaning in its own palace borrows the meaning of its twin, shown with a dashed "via Bashkir twin …" chip and never over a real entry. That adds about 2,400 Tatar and 470 Bashkir entries. Twins come from machine-translation data, so they are likely equivalents, not checked ones.

---

## TV, radio and live captions

`playlists/*.m3u` hold channel lists (Russia and Turkic regions,
Cyprus, Romania, Moldova, Czech Republic, Egypt), each with only the matching
epgshare01 guide files. They open straight in VLC, and the live-subtitle tool
reads them (`--playlist playlists/russia-turkic.m3u --pick 1`).
`tools/build_channels.py` turns them into the cards of the **🌍 World TV**
room; `--check` runs in the health check. On the laptop,
`python tools/check_streams.py` tries each stream for one second of sound and
saves `playlists/stream_status.json`; rebuild the cards to show the result.
A failure means "did not play from this laptop that day" (geo-blocks, VPN,
headers), not "dead".

`find_media.bat` searches open radio, podcast and TV directories in Tatar, Bashkir and Turkish words and keeps only what plays from your PC.

### Live subtitles beside VLC

`tools/live_subs/` captions Bashkir, Tatar and Russian speech live while you
watch a channel, labelling each stretch BA / TT / RU so code-switching shows,
with the English in grey under each line (offline NLLB-200). Tagalog and
Turkish have a one-language mode (`--lang tl` / `--lang tr`). Captions are
saved per language in `Desktop/BashTat Captions/` (Bashkir, Tatar, Russian,
Tagalog, Turkish).
Offline on the laptop CPU (GigaAM Bashkir + Russian models, text language-ID,
the Kazakh→Bashkir corrector from the Turkic transcription repo as fallback).
Turkish shows in a browser tab: double-click `turkish_captions.bat` (shortcut "BashTat Turkish captions"), press Share a tab, pick the show. See [tools/live_subs/README.md](tools/live_subs/README.md).

---

## Windows helpers (double-click)

| File | What it does |
|------|--------------|
| `BashTat.bat` | **The one app** in your browser at http://localhost:8600 (all four palaces, clips and paintings, offline). Keep its window open while you study |
| `run_app.bat` / `run_app.ps1` | Starts the Streamlit app at http://localhost:8501; installs `requirements.txt` the first time |
| `open_browser_app.bat` | Opens `web/bashtat.html`, the one-file browser app (no Python needed) |
| `run_captions.bat` | Live captions: pick a browser tab, VB-Cable, the microphone or a YouTube link, then the language (ba, tt, ru, tl, tr) |
| `record_audio.bat` | Records every Bashkir and Tatar text that has no clip yet, offline, and carries on where it stopped (see Audio gaps below) |
| `record_russian_batches.bat` | Records the Russian example sentences (or, with `--what words`, the dictionary words listed in `tools/russian_voice/dictionary_words.txt`, chosen by `pick_words.py`; with `--what phrases`, the dictionary's phrases of several words) offline in a window with the time left, and commits and pushes to the current branch (never `main`) after every 600. Close it to pause, run it again to go on. `tools/russian_voice/spoken.tsv` holds the sentences with numbers, written out by hand; the voice chooses the stress itself and can be wrong |
| `stop_recording.bat` | Pauses `record_audio.bat` at its next save point |
| `push_recordings.bat` | Puts the clips you recorded on GitHub: shows how many are new, asks, then pushes them as a new `recordings-<date>` branch (never `main`) and opens the pull-request page. Your folder is not changed |
| `fix_letters.bat` | Fixes how the offline voices say ң (Tatar, Bashkir) and ҙ (Bashkir): a 10-minute listen test, your pick per letter, then an offline re-record of every clip with that letter (stop/resume safe). See "Fixing ң and ҙ" below |
| `find_media.bat` | Searches open radio, podcast and TV directories (radio-browser.info, Apple Podcasts search, iptv-org) in Tatar, Bashkir and Turkish words, keeps only what plays from your PC, and writes `app/data/world/media_found.json` (room 📻 Radio & podcasts) and `playlists/found_<lang>.m3u` (World TV, VLC) |
| `paint.bat` | The paint app (http://127.0.0.1:8766): a picture for every station, Perch room and walk scene of the four Minds (`app/data/paint/prompts.json`). Each prompt names the place and its land and the room's scene. Paint on the PC (SD-Turbo, offline) or online (FLUX.1-schnell on your free Hugging Face minutes); edit the prompt, 🔁 for another try; choose 4 steps to watch the picture improve step by step. Every paint is kept (`<id>.v1.jpg`, `.v2.jpg`, …); click a small picture to choose which one the palace shows, and 🔁 in the walk rotates through them all (🎨 Repaint in the walk opens the paint app at that picture). Pictures go to `palaces/<palace>/pictures/` and show at each station and pook room when you walk a palace (Streamlit and the browser page) |
| `paint_all.bat` | Paints every missing picture of all four Minds offline (SD-Turbo on the PC), in a window that shows how many are done and how long is left. Never overwrites a picture you made. A live gallery opens in your browser (`palaces/painting_now.html`, reloads every 5 s): the picture being painted with its prompt, then every finished one, newest first. `stop_painting.bat` pauses it after the current picture; run it again to carry on. Commit `palaces/*/pictures/` to put them on GitHub |
| `import_words.bat` | **Word inbox.** Collect words anywhere, even offline, then bring them in. Type rows into `inbox/bashkir.tsv`, `inbox/tatar.tsv` or `inbox/turkish.tsv` (Excel or Notepad, TAB between columns: word, english, place, room, sentence, sentence_english, source; only word and english are needed), or use the app's **➕ Add word** room: on BashTat.bat it writes straight into the inbox; opened as a file it keeps the words and downloads `bashtat-inbox-<palace>-<date>.tsv`, which the import picks up from Downloads. `tools/import_words.py` skips words the palace already has, finds twins in the other Minds (Apertium twin list, or the same English meaning), adds the rest to `app/data/<palace>/my_words.json` (kept apart from `lexicon.json`, which `import_open.py` rebuilds), archives the rows in `inbox/done/`, and leaves rows that need fixing in the inbox. Your words then show in the Dictionary (✍️ yours), Example Sentences, the ➕ Add word room, and `audio_gaps.py` area "my words", so `record_audio.bat` records them next. `--dry-run` shows what would happen. This repo is public: whatever you write in the word, sentence and source columns goes public once committed, so keep private notes out |
| `hunt.bat` | **📚 Text hunt.** Bring in books and texts you find. In the app's 📚 Text hunt room, choose a `.txt` or `.md` file (or paste text): it cuts it into sentences, says how many words your dictionary knows, finds inside their endings, or doesn't know yet, and lists the new words with ➕ inbox buttons. Choose whether it can be shared: **🌍 open** (public domain, CC, your own writing; give the source and licence) is kept in `corpus/open/<palace>/` and goes to GitHub; **🔒 private** (a book you own) is kept in `corpus/private/<palace>/`, which is git-ignored, and its sentences show only on BashTat.bat. Then double-click `hunt.bat`: it cuts every text into sentences (`tools/corpus.py build` → `app/data/<palace>/texts.json`, and `texts_private.json` on this PC), imports the word inbox, records the sentences offline (area "my texts" of `audio_gaps.py`; Bashkir and Tatar, not Turkish yet), rebuilds the app, and runs `push_recordings.py`, which now also brings open texts, their sentences, your words and the inbox files, and never a private text or its clips. Offline, the commit waits on this PC as a branch; run it again when you're online. The words your texts use that the dictionary lacks are in `hunt/<palace>-unknown.tsv`, most frequent first: write their English in the inbox and run `import_words.bat`. Saving texts needs BashTat.bat (localhost); `record_audio.bat` option 1 skips "my texts", so it never records a whole book by surprise. **▶ buttons:** on BashTat.bat the Text hunt, ➕ Add word and ⚙️ Settings rooms have ▶ buttons (Process my texts, Import my words, Record missing audio, Paint missing pictures, Push to GitHub, Pause). Each starts that .bat in its own titled window (POST `/run` in `tools/serve.py`, which starts only the helpers listed in `JOBS`), so you never leave the page; when the window finishes, press F5 to see the result. **Safety:** `serve.py` answers saves, ▶ jobs and private texts only for its own page (Host must be localhost/127.0.0.1 on its port, any Origin must match, saves must be JSON), so another website open in the browser can't use it; every file read checks the Host too, and private files (`corpus/private`, `songs/private`, `texts_private.json`, `hunt/`, `.git`) are never served as files; ▶ Process my texts and ▶ Push to GitHub ask before anything goes public |
| `tools/forms.py` | **Find a word inside its endings.** Type *китапларны*, *укыйм*, *йылда* or *gidiyorum* in 🔊 Audio Dictionary: when the exact word isn't there, the app shows the dictionary word inside it with its endings (*китап* "book" + plural + object). The common endings and irregular forms (*миңа* = *мин* "to me") of all three languages are in `app/data/shared/endings.json`; the rule tries every reading up to three endings deep and keeps the one with the fewest endings, then the longest stem; verb stems are matched to their dictionary form (*укы-* → *уку*, *урынлаш-* → *урынлашыу*, *git* from *gid-*). It is a guess, marked as one. `python tools/forms.py --coverage` measures it on the example sentences: it finds about 4,800 Tatar, 3,000 Bashkir and 6,100 Turkish word forms that the dictionary misses as written. Names (*Том*) and words the dictionary lacks (*кирәк*) stay unfound: add those through the word inbox |
| `make_shortcuts.ps1` | Run once: puts "BashTat app", "BashTat browser", "BashTat captions", "BashTat record audio", "BashTat stop recording" and "BashTat push recordings" shortcuts on the Desktop (plus "Gul build (Turkish)") |

---

## Editing and rebuilding

**Edit the source, then rebuild. Never edit a generated file by hand.** Every builder gives the same result when run twice, and `--check` tells you whether its output is current.

| To change | Edit | Then run |
|---|---|---|
| A Tatar word or station | the Tatar Vault in Obsidian | `python tools/vault.py build` in `palaces/tatar`, then `python tools/build_tatar_mind.py` |
| A Turkish word or station | the Türkiye Vault in Obsidian | `python tools/turkish_vault.py build`, `python tools/build_turkish_mind.py` |
| A new Bashkort station | `tools/bashkir_new_stations.json`, plus its rooms in `station_rooms.json` and its main scene in `station_scenes.json` | `python tools/build_bashkir_mind.py` |
| A Perch | `pook.json` in `app/data/bashkir` or `tatar`, or the Türkiye Vault's `pook/` notes ([recipe](docs/perch-recipe.md)) | `python tools/build_perches.py` |
| A shared walk | `palaces/russian/words.tsv` and `perches.json` | `nature_media.bat` for clips and pictures |
| Planned places | `app/data/shared/mind_map.json` | `python tools/mind_map.py` |

After any of these, refresh what depends on them:

```sh
python tools/paint/make_prompts.py    # picture prompts
python tools/build_net.py             # the graph
python tools/build_explorer.py        # explorer/data.js and web/bashtat.html
python tools/mind_map.py              # docs/mind-maps.html
python tools/readme_counts.py         # the numbers at the top of this file
```

### Bringing a palace in again

```
python tools/import_palace.py tatar /path/to/tatar-memory-palace
python tools/import_palace.py bashkir /path/to/Bashkort_Dictionary /path/to/Basqort
```

It copies the tracked files (never caches), writes `PROVENANCE.json` with the source commit and an md5 per file, and gives the same result when run twice. Careful: it overwrites files in the palace folder, so edit the vault here OR in the old repo, not both.

---

## Health checks, tests and CI

Every push and pull request runs two GitHub checks. `main` accepts a merge only when both are green.

| Check | What it proves |
|---|---|
| **health** (`.github/workflows/health.yml`) | the folders and provenance are in order; the main generated files match their sources; Python and JavaScript compile. It posts a short report |
| **tests** (`.github/workflows/tests.yml`) | the unit tests pass: tools, data, both verb engines, every Streamlit room, the Tatar vault round trip, and the Bashkir clips against their index |

Some of what the tests hold on to:

- The Tatar verb engine exists in Python and in JavaScript, and both must match a hand-checked answer table and each other, for every verb.
- Every station has seven pictures' worth of rooms and fourteen different words.
- The graph has no broken links, and every machine-made twin is marked unverified.
- Every dot on the map lies inside its own republic, and no page asks the internet for map tiles.
- The local server answers saves and private files only for its own page.

Run them yourself:

```sh
python tools/check.py                              # quick health check, no packages needed
pip install -r requirements.txt av numpy           # once, for the tests
python -m unittest discover -s tests
```

The full list of `--check` commands is in [AGENTS.md](AGENTS.md).

---

## How changes are made

1. One idea, one branch, one pull request. Nothing is pushed straight to `main`.
2. Edit the source, run its builder, run the checks.
3. Look at the result the way a person would: open the room, press ▶, look at the pictures.
4. Update this README in the same pull request.
5. Merge when **health** and **tests** are green.
6. Long jobs (recording, painting) run on the PC in a window with a title, progress and time left.

---

## Conventions for anyone editing

- **Terms stay stable.** Palace, locus, station, Perch and room mean what the [Glossary](#glossary) says.
- **The field `bashkir` in the data means "the word in this palace's language"**, also for Tatar and Turkish. The name came with the first app.
- **Clip names** are a hash of the tidied text, so the same text always finds the same recording.
- **Station ids never change** once people have progress on them. Turkish ids (`st_tr_NN`) run along the whole walk, so inserting a station there means renaming pictures too.
- **Culture in its own terms first,** then compared. Say where a claim comes from. No single source for a cultural fact.
- **Ask first** before naming a real person or institution.
- **No CDNs.** Everything the page needs is in the repository.

---

## Privacy, sources and licences

**This repository is public.** Personal notes, private people, copyrighted book text, private texts and their recordings, and passwords stay out. Your progress and journal stay in your own browser. Private texts live in `corpus/private/`, which Git ignores and the local server never hands out as files.

| Material | Source | Licence |
|---|---|---|
| Bashkir words and phrases | Google SMOL / GATITOS | CC BY 4.0 |
| Dictionary entries | Wiktionary, through [kaikki.org](https://kaikki.org/) | CC BY-SA |
| Example sentences | [Tatoeba](https://tatoeba.org/) | CC BY 2.0 FR |
| News-style sentences | FLORES+ | CC BY-SA 4.0 |
| Tatar–Bashkir and Turkish–Tatar twins | [Apertium](https://github.com/apertium/apertium-tat-bak) | GPL-3.0 |
| Computer voices | Meta MMS | CC BY-NC 4.0: for study, not for sale |
| Map outlines | Natural Earth | public domain |
| Map code | Leaflet 1.9.4 | BSD-2-Clause |

The repository has no overall licence file yet, so the code and original writing are not automatically free to reuse. Please ask.

**Where the first palaces came from.** The originals keep working, and each import records its source commit in `PROVENANCE.json`:

- [Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary) (the Bashkir app)
- [Basqort](https://github.com/MasonMorr19/Basqort) (the Bashkir voice maker and palace plan)
- [tatar-memory-palace](https://github.com/MasonMorr19/tatar-memory-palace) (the Tatar vault and app)

---

## What is not certain yet

- **No native speaker or teacher has checked the whole word list.** Two dictionaries agreeing is good evidence, not proof.
- **Twins are machine-made guesses** until someone confirms them.
- **The voices are synthetic.** Learn rhythm from them, and check hard sounds with a real speaker.
- **Some place facts have one source.** Those are marked `unsure`.
- **The walks are partly imagined.** A boy with a reed flute in Сермән is a scene to remember words by, not a report.
- **The pictures are generated** and do not show the real places.

Corrections are welcome: open an issue with the word, what is wrong, and where you know it from.

---

## Roadmap

- [x] Four Minds in one browser app, fully offline
- [x] Seven pictures at every station, two words each
- [x] Three shared walks in four languages
- [x] First three stations of the upper Ağiҙel
- [ ] The other 23 Bashkort stations, leg by leg: words and voices are ready, pictures and place facts are being checked
- [ ] The owner's Tatar, Turkish and Russian picks (see [docs/mind-maps.html](docs/mind-maps.html))
- [ ] Recordings of the Turkish example sentences (PC and Streamlit)
- [ ] A Turkish Verb Lab and StoryMap ([plan](docs/turkish-plan.md))
- [ ] Better pictures for scenes that miss their words
- [ ] A look through the words by native speakers

---

## Glossary

| Word | Meaning here |
|---|---|
| **Mind** | one language's side of the app: its palace, rooms, voice and progress |
| **Palace** | the whole walk of one language |
| **Locus** (plural *loci*) | a place in the walk, such as Ufa or Konya |
| **Wing** | how the app shows a locus, or a Tatar theme such as *Family* |
| **Station** | a stop in a locus that holds words |
| **Perch** | a small real place inside a locus, where the eagle lands. Called *pook* in the older files, after the Tagalog word for place |
| **Room** | in a place, one of the seven views (Eagle's eye … Lookout). In the app, a page in the sidebar |
| **Lantern** | the light a station keeps once you have practised it |
| **Beats** | a word cut into spoken pieces: ба-тыр, рәх-мәт |
| **Twin** | the matching word in a sister language |
| **Vault** | an Obsidian folder of notes that is a palace's master copy |
| **Origin** | the older or foreign word a word came from, such as Arabic *qahwa* for *кофе* |
| **Cousin** (cognate) | the same old word, alive in two languages |
| **Cypher** | the question language of Neo4j |
| **OCM** | Outline of Cultural Materials: codes anthropologists use to sort themes |
| **Leitner box** | a review method: remembered cards rest longer |
| **Ағиҙел / Идел / Кама** | the rivers Belaya, Volga and Kama, which the walks follow |
| **Шихан** | a lone hill standing on the plain near Sterlitamak |
| **Һабантуй** | the plough feast, with wrestling, races and games |
| **Ҡурай** (kurai) | the Bashkir reed flute |
| **Тыныслыҡ / тынычлык / barış** | peace, in Bashkir, Tatar and Turkish |
