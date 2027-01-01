# BLUE ATLAS · Build a memory level
**Shared handbook and implementation handoff · 2027-01-01 · revision 1**

For BashTat Palace and Diwa ng Tahanan. Start here before creating a new room, route, story, graphic, language lesson, or animated film. One canonical method, mirrored in both repositories for offline reading. This is a proposed development standard, not a claim that every feature below is already integrated.

## 1. The purpose: remember by walking

A level is a deliberately ordered journey through meaningful places, not a collection of floating vocabulary cards. The learner sees a distinctive thing, connects it to a word or idea, performs an action, recalls it without the answer, and returns later. The same learning record should work on paper, in Obsidian, on a phone or laptop, in VR and in a short film.

**Our vocabulary**

| Term | Meaning | Example |
|---|---|---|
| Locus | A recognizable place in a journey | Ufa monument overlook; a fictional Bulacan market |
| Anchor | A stable, individually identifiable cue at a locus | A particular leaning tree beside the path |
| Imago (mental image) | The learner's memorable association | A tree gently leaning over a river, branches holding a book |
| Tether | A deliberate route link or semantic relationship between two anchors | Follow the footpath; contrast tree and stone |
| Perch | A small explorable room or sub-place with a focused activity | A market stall or a museum exhibit |
| Hearth | The place where a lesson begins and where a learner can return safely | An entry courtyard with a route list |
| Thread | A connection that can be revisited, with its type and evidence | Same theme, recall contrast, reviewed language relation, or route edge |
| Rehearsal | Active retrieval at spaced intervals | Recall the word at the tree, then revisit tomorrow |
| Pulse | A visualization of deliberately approved knowledge additions | A lit anchor or a newly drawn thread, not a mastery score |

Inspiration: Anthony Metivier's [Method of Loci: How to Memorize Anything (Permanently)](https://youtu.be/iOVr7K7x6Bo?is=9rwPjffhbF7vt4GP). The shared screenshots illustrate individual loci and an ordered journey connecting them. The terminology, level contract, sample imagery and implementation plan here are our own adaptation; do not copy the video's artwork, claim a full transcript was reviewed, or guarantee permanent memory.

## 2. The level-building loop (do this in order)

1. **Choose one clear objective.** Example: retrieve the Bashkort word for tree from a picture without seeing the text, explain the meaning, then recognize it in a different scene. Start with one word and one location; add 3–7 anchors only after that works.
2. **Locate the source.** Copy the exact surface form, language, meaning, source identifier and review status. Keep dictionary senses separate from tokenization and from a learner's invented association. Keep Unicode intact (especially Bashkort, Tatar and Turkish characters); do not silently transliterate or fold distinct letters. If two sources disagree, record both and hold the answer for a fluent reviewer.
3. **Select a place.** Use a familiar or distinctly imagined locus, with a clear entrance and an exit. Draw a top-down plan: spawn, path, anchor, safe boundary, return point. Distinguish documented geography from simulated or imagined scenery. Do not put an anchor on a moving NPC or unstable object unless you deliberately define a stationary fallback.
4. **Invent a mental image.** Use one concrete subject, distinctive shape, texture, color and believable or surprising action. Make the image memorable because it has meaning, not because it is noisy. Let the learner choose a different image privately. Do not pretend an invented pun is an etymology.
5. **Tether image to word.** Ask what the learner sees, hear or reads the source word, then asks them to explain why the image reminds them of the meaning. Use a second tether only if the relationship is explicit; semantic edges, route edges and proposed linguistic cognates are different kinds. Never infer cognacy from similar sound alone.
6. **Storyboard the encounter.** Four beats: arrive / notice / act / recall. Specify camera and walking perspective, what is heard, player action, feedback, accessible alternatives and an exit. Keep fictional dialogue labelled as authored draft.
7. **Graybox first.** Make a desktop room using simple geometry, stable IDs, collision and a visible exit. Put the cue where it has a stable silhouette at eye level; keep readable contrast and safe movement. Test one anchor with keyboard and touch before modeling a whole city.
8. **Add interaction.** Inspect an object, reveal exact word/meaning, replay permitted existing audio (or caption-only), hide answer, then recall. Support wrong answers and retries without penalty. Always allow a learner to leave; never require a perfect answer before navigation.
9. **Add review scheduling.** Persist only minimum local progress keyed by content ID and revision. Give correct immediate feedback and plan a retrieval visit; see section 5. Claim independent recall, not mastery, based on actual attempts.
10. **Add atmosphere last.** Use a small number of original assets, selective lighting and optional quiet ambience. Render nicer graphics independently of the runtime. Keep captions, contrast and reduced-motion mode equally usable without sound or effects.
11. **Test the smallest version.** Compare source text and IDs; run desktop and mobile interaction checks; verify offline re-open, data privacy and rights. Test native Godot and actual Quest/controller separately. Do not merge because a simulated headset or CI was green.
12. **Hand off and publish deliberately.** Save the source ledger, editable inputs, scene manifest, proof of tests and outstanding gates. Open a small isolated PR. Keep private progress, private media and raw vault content out. Preserve older checkpoints and follow the three-version release cadence when appropriate.

## 3. Two concrete examples, ready for graybox

### A. BashTat: The Tree on the Ufa Edge

Reuse the path anchor from [The Rider at the Edge, PR #205](https://github.com/MasonMorr19/BashTat-Palace/pull/205). Existing route uses seven rooms with IDs: eagle, gate, path, heart, close, listen and lookout. Its level file uses word key agas at path. The public VR README documents **ағас** (tree, wood) and an attributed existing recording by Borovi4ok, CC BY 3.0; verify exact pronunciation and the license before reusing. This proposed new learning exercise chooses the tree sense and does not alter that existing story.

| Element | Specification |
|---|---|
| Objective | Recall ағас from a distinctive tree and correctly distinguish it from stone |
| Place | Imagined study path at the Ufa overlook, not a surveyed model |
| Anchor | One leaning tree on the river side of a safe path; logical ID ufa_salawat:path |
| Mental image | A tree holds a book in its branches. The learner imagines opening its bark like a page; no cultural or linguistic fact implied |
| Tether | Arrive from gate and follow path toward heart; optional semantic contrast tree vs stone, not a morphological rule |
| Action | Walk close, inspect the trunk, touch or select a wooden leaf-shaped plaque, reveal the word, hide it, then answer |
| Retrieval | Picture → type or say word, word → meaning, unfamiliar tree photo → meaning; offer reveal and retry |
| Atmosphere | Wind, river, quiet; no new voice or music generation required. Speech optional with readable captions |
| Exit | Clearly marked return to gate or continue to heart; no forced movement near simulated cliff |
| Status | Draft exercise, source-backed gloss; fluent reviewer, real Quest, audio and retention gates pending |

Seven route cues for a later expansion: eagle/ҡала (city), gate/халыҡ (people/nation), path/ағас (tree/wood), heart/иркенлек (freedom), close/таш (stone), listen/ел (wind), lookout/тыныслыҡ (peace). These are existing project draft associations, not native-verified new translations. Revisit the source keys within the candidate branch before import.

### B. Diwa: The Water Jar by the Market

The existing public [tubig word note](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/TAHANAN%20Vault/words/tubig.md) has tl: tubig, en: water, cat: noun, verified: no, relations to food/drink, science, uhaw and landscape words. Preserve the exact note and vocabulary ID; teacher review still pending. No edit to private vault or note is required for this exercise.

| Element | Specification |
|---|---|
| Objective | Recall tubig from a vessel of water, distinguish it from the vessel itself, recognize it at a second water cue |
| Place | Fictional small Bulacan-inspired market stop, not a real mapped route |
| Anchor | A blue ceramic water jar under a stall awning; proposed ID diwa:market-water:jar |
| Mental image | The jar catches daylight and a wave appears inside as the learner turns it; the word means water, not jar |
| Tether | Follow a shaded footpath from the entrance; optional theme relationship to food/drink and uhaw only after sourcing; never invent grammatical or historical relationships |
| Action | Tap/inspect water surface, reveal tubig and the gloss, close it, choose or enter the word, retry after feedback |
| Retrieval | Picture → word; word → meaning; transfer cue at a plain drinking glass, then recall at next visit |
| Atmosphere | Caption-first market scene, optional independently licensed ambient layer; no private images, names, voices or progress |
| Exit | Walk back to hearth or continue to next station; mobile cards mirror the same order |
| Status | New fictional exercise proposal, source note unverified; no change to current vault or app |

To connect the two worlds, create a reviewed theme tether for **water/tree/landscape** as appropriate, not a linguistic equivalence. The learner can use the same recall structure across languages while keeping each language's dictionary and scripts authoritative.

## 4. The portable level packet (template, not existing runtime schema)

Create a small versioned JSON beside the scene and a Markdown handoff. Reuse actual IDs from the target repository; do not create duplicate IDs for an existing anchor. The following valid JSON illustrates a single draft exercise, with a proposed exercise ID distinct from the existing anchor ID; it is not drop-in data for the current app.

~~~json
{
  "schema": "blue-atlas-level-draft-v1",
  "level_id": "ba-ufa-tree-study",
  "revision": 1,
  "status": "draft",
  "language": "ba",
  "place": {
    "name": "Ufa overlook study path",
    "geography": "imagined-study-space"
  },
  "anchors": [
    {
      "anchor_id": "ufa_salawat:path",
      "word_id": "agas",
      "surface": "ағас",
      "gloss_en": "tree, wood",
      "target_sense": "tree",
      "source": {
        "repository": "MasonMorr19/BashTat-Palace",
        "path": "app/vr-expanding-world/README.md",
        "review": "source-backed; fluent review pending"
      },
      "image": {
        "description": "Leaning tree holding a book in its branches",
        "kind": "original mnemonic illustration",
        "asset": null
      },
      "interaction": "inspect, reveal, hide, recall, retry",
      "prompt": "What is the Bashkort word for tree?",
      "audio": null
    }
  ],
  "tethers": [],
  "rehearsal": {
    "initial_days": [0, 1, 3, 7, 14, 30],
    "progress_storage": "local-only"
  },
  "gates": {
    "source": "draft",
    "linguistic": "pending",
    "rights": "pending",
    "desktop": "pending",
    "mobile": "pending",
    "physical_quest": "pending"
  }
}
~~~

When implementing an adapter, validate required fields, schema version, unique IDs, route endpoints, language and Unicode, bounded asset paths, finite positions if present and exactly referenced clips. Null means unavailable, not a placeholder recording to invent. Unknown IDs and invalid imports fail without mutating prior state. Keep an immutable source revision and a separate local progress revision; export only explicit approved metadata. Do not add a new runtime format until a mapping to existing data files is agreed.

**Suggested folder for a single experiment**

~~~text
G-G/06-EXPERIMENTS/<level-id>/
  README.md              objective, launch, source ledger, limitations
  level-draft.json       approved portable metadata after review
  storyboard.md          four beats with visual, caption, action and feedback
  assets/                original or licensed low-cost local files
  index.html             standalone desktop/mobile graybox (if chosen)
  tests/                 input, recall, offline, privacy and render checks
  evidence/              public-safe QA receipts only
~~~

The main app remains untouched until a small adapter to its existing data model passes review. If the experiment is in Diwa, use a separately scoped folder within that repository and its existing vault → data → browser pipeline. A source note, picture, audio and room should point to the same stable semantic ID, not duplicate the original learning content.

## 5. Hearth & Thread: make retrieval a real activity

- On first visit, show the cue, word and source gloss; let the learner inspect and form their own association. Hide both word and answer before recall.
- Record a local attempt as independent, hinted, or missed; reveal after an honest try or on demand. User can self-assess speech; do not pretend ASR is a fluent reviewer.
- Example starting interval sequence: now, 1, 3, 7, 14 and 30 days. After a miss, show the cue and answer then offer a short retry and next-day revisit; advance after unhinted success. Make intervals configurable; this is a starting heuristic, not a clinically validated optimizer or promise of permanent learning.
- At a future visit, cue with image only; also reverse the prompt and try a different context. Track delayed attempts independently from immediate practice and from media completion. Report counts and dates, not imaginary retention statistics.
- Existing Diwa Pagsasanay already has a five-box spaced review drill (see app README); map the draft level's events to that system if feasible instead of duplicating scheduling. BashTat has gentle review and the [Hearth & Thread isolated rehearsal PR #206](https://github.com/MasonMorr19/BashTat-Palace/pull/206). Keep the new experiment isolated until the mapping is tested.
- Portable Obsidian template: use the existing note shape, append a reviewed local association field if needed, and maintain a source-backed relation. Example fields: anchor_id, word_id, imago, tether_kind, source_ref, review_status. The note is master; exports are read-only. Keep personal imagery and privately held notes in the local vault.
- Pulse of Knowledge is a distinct approval timeline. Only human-approved metadata events may illuminate a new anchor or thread; no raw text, voice, personal paths or automatic import. A glow says an addition was approved, not that a learner mastered it or the relationship is linguistically verified.

## 6. Build the scene, not just the interface

**A practical graphics pipeline**

1. Sketch top-down layout and four storyboard thumbnails. Establish units and a safe spawn. For desktop graybox, keep walking, pause, keyboard/touch controls, caption mode and reset. For VR, provide comfort options, clear teleport target and stationary alternative; avoid forced flight or camera motion.
2. Make an original Blender mesh with named materials, UVs, sane scale and transforms. Use a light runtime GLB and a separate higher-fidelity render asset. Preserve source .blend and license ledger. Check texture sizes, silhouette at distance, clipping, collision, scene load time and stable frame pacing on the lowest target machine.
3. Use the project's existing WebXR/browser world for first integration, Godot/OpenXR for native experiments; use Unity or Unreal only for independently measured visual studies. Do not attempt to replace the entire existing world or graft three engines into one runtime. Reuse a shared asset/ID contract.
4. For a resident or guide, start with the compatible 22-joint rig and optional documented 26-joint helper rig. Verify skinning, joint names, origin, idle/walk/gesture, held objects and animation in the target engine. Use actual animation not imagined joints; external auto-rig (e.g. Hyper3D) is an optional licensed, cost-reviewed candidate, not a requirement.
5. Layer visuals purposefully: silhouette and route first, directional light, material response, context, then nonessential effects. Keep critical information visible in low-quality mode. Quiet UI must preserve all controls, no animation-only feedback. Use semantic focus, visible labels and reduced-motion support.
6. Separate five audio stems: speech, vehicle/object, environment, interaction, human details. Caption exact reviewed words; keep dialogue intelligible and mute/quiet controls. Use existing rights-cleared recordings by exact text ID. Original or licensed material only; no fetching protected tracks or copying a broadcast. No personal cloned voice or keys in GitHub; no new recordings, external uploads or paid generations without owner approval.

**Geo Lab and graphics integration**

Start with one documented V58 Ufa museum district, not a globe rewrite. [Map source register](https://github.com/MasonMorr19/BashTat-Palace/blob/main/app/vr-expanding-world/MAP%20SOURCES%20V58.md) and [mapped district build report](https://github.com/MasonMorr19/BashTat-Palace/blob/main/app/vr-expanding-world/Mapped%20District%20Build%20Report.json) are the baseline; schematic demo count 56 footprints, six named streets and 24 mapped heights is a historical project snapshot, not surveyed accuracy. Use [QGIS](https://qgis.org/) for checking bounds/CRS and source provenance. Separate real mapped districts from fictional Tahanan, and do not replace the current map until one source-backed pilot works.

| Library family (forks already identified in owner account) | Proposed role |
|---|---|
| maplibre-gl-js, react-map-gl | Basemap/buildings; React wrapper only if a React host is actually needed |
| turf, terra-draw, ngraph.path | Distance/bounds, reviewable area drawing, route graph |
| supercluster, h3-js, deck.gl | Dense map markers, coarse non-sensitive cells, research overlays only where useful |
| PMTiles, overturemaps-py | Bounded offline map tile package, optional source comparison |

Use an approved bounded local tile archive/Range-capable server; keep local fonts, sprites and style, verify attribution, ODbL obligations and per-layer data licenses. No private learner location, live tracking, external tile calls or production coordinate change. Use source IDs and reviewed geometry; test independently before integrating.

## 7. Design Lab, evidence and knowledge exhibits

The two supplied standalone browser prototypes live in BashTat under G-G/06-EXPERIMENTS/level-building-lab. Open the HTML files locally (download from GitHub; GitHub file preview is not a running application). No installation, API key, network or account is required for the demos. They are intentionally separate from the current production application:

- **Design Lab:** Studio (cinematic blue/gold), Archive (editorial paper), Quiet (calm, high contrast) themes. Switch actual tokens, view the schematic Geo Lab, synthetic Pulse, silent TV storyboard, and recorded evidence desk. Source registry covers the ten UI-design references below. Isolated desktop/mobile demo passed 18 browser checks, including reduced-motion, navigation/filtering, and no page network requests/errors.
- **Pulse of Knowledge:** seven existing Ufa route anchor IDs, twelve invented events, five illustrative links; replay, pause, step, filter, select an anchor, optional approved JSON fixture. Passed 24 local model/Chrome checks, including rejected invalid and unapproved imports. No actual vault, personal notes, audio, retention proof or physical Quest use.

These are historical local test receipts, not live CI or evidence of a deployed native app. Repeat tests on current code. The Windows Chrome QA scripts and JSON receipts are supplied alongside the original HTML; allow tests to write PNG and JSON receipts within a disposable working copy. The scripts use the standard Windows Chrome path and local Node with WebSocket support. On other OSes adapt the browser executable, then record the changed test environment. Do not commit screenshots containing private material.

**Reference registry (no external skills installed or executed)**

| Reference | Use or hold |
|---|---|
| [superdesign-skill](https://github.com/superdesigndev/superdesign-skill) | design direction; hold hosted login/upload |
| [agentic-design](https://github.com/Hyper-AI-Lab/agentic-design) | start with process and rendered accessibility QA |
| [better-design](https://github.com/marvkr/better-design) | token guidance; hold MCP/key setup |
| [better-react-web-ui](https://github.com/aladicf/better-react-web-ui) | React typography reference; license requires review |
| [scroll-world](https://github.com/oso95/scroll-world) | cinematic sequencing; hold paid provider |
| [Sharp-design](https://github.com/ostaver/Sharp-design) | start with distinct design languages |
| [frontend-inspo-mcp](https://github.com/notsointresting/frontend-inspo-mcp) | reference; hold MCP and review third-party rights |
| [screenshot-to-code](https://github.com/abi/screenshot-to-code) | reference; hold paid/API and screenshot upload |
| [web-element-repositories](https://github.com/ZenithFr/web-element-repositories) | start as catalog, check each source |
| [universal-ui-skills](https://github.com/thakur698/universal-ui-skills) | start with structured design and QA |

Other UI references for selective research, not dependencies: affectUI (agent desk), EvilCharts (study and R data charts), beUI (controls), React Bits, Magic UI and Aceternity (occasional opening effects), Devault and HorizonX (design reference). Check each current license, costs, network behavior and accessibility; avoid stacking animation libraries. A public repository or fork is not permission to redistribute any asset or install arbitrary agent instructions.

**Five more exhibit ideas** (future; link and attribute source rather than copying blindly):
1. Time Machine Streets: compare two rights-cleared historical maps to a modern bounded district (Old Maps Online, David Rumsey).
2. World Window: fictional train, ferry or airplane window with a deliberately studied place, local time and weather (no live surveillance or paid feeds).
3. Universe Elevator: turn scale comparisons into walkable original visual stations; use a reviewed factual source such as NASA Eyes.
4. Museum of Impossible Comparisons: use sourced public data (Our World in Data, World Bank, Gapminder, Observable) to make a walkable R/CSV chart. R analyzes curated source rows; never writes the master vault.
5. Living Library: an attributed rights-cleared artwork or manuscript, a knowledge question and a recall anchor (Met open access, Library of Congress, Project Gutenberg where public-domain status applies). Pharos Ember / Kiwix-style local open-knowledge catalog is an optional inspiration; use authorized archives only. Offline learning works without scraping or redistributing restricted content.

## 8. BLUE ATLAS TV: the level as a film

One learning packet produces a short film, an interactive scene, a thumbnail and a practice card. Do not build a new TV service before one short works. See [graphics and TV workshop PR #207](https://github.com/MasonMorr19/BashTat-Palace/pull/207).

First cinematic pilot **BA-TV-001**, 12 seconds at 30 fps (360 frames), original silent story:
- 0–3 s: night train approaches an amber lantern; title establishes the journey.
- 3–6 s: detail of the lantern/anchor, cue without revealing answer.
- 6–9 s: rider at a fictional overlook, original graphic transition.
- 9–12 s: recall question and fade, no claim of real geographic accuracy.

For a lesson film, render the original scene in Blender from a shared asset manifest. Keep runtime low-poly assets separate from high-fidelity film lighting. Match renderer version, settings, asset hashes and frame ranges on each authorized LAN worker; export PNG frames then assemble locally into H.264 MP4 with approved subtitles. Example for silent image sequence with numbered frames starting at 1: `ffmpeg -framerate 30 -start_number 1 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p -an preview.mp4`. Check 360 frames, duration, readability and rights. Do not run any paid external generator or start live OBS streaming automatically. A preview, display recording and offline render are different receipts.

A future Workshop TV catalog has Watch, Create, Render & Review views. Serve only approved original/rights-cleared media on an authenticated private LAN; laptop, mobile and Quest can use ordinary video playback and captions. Start loopback only; no public network binding or remote jobs without explicit authorization. Never rehost protected TV streams or paid-course collections.

Thumbnail brief for Qwen (manual, optional): 16:9 original cinematic still of the leaning tree beside a river at dawn, blue-gold palette, one subject, broad negative space for large readable text, distinct silhouette, no figures based on real people or copyrighted franchise artwork. Add “WALK YOUR MEMORY” separately. Candidate honest title: “What If Your Memories Had a Map?” For vertical short use a separate 9:16 crop. Save original source, prompt, tool/rights metadata and human review; no automatic posting.

## 9. Run and test from the existing repos

**BashTat Palace**
- Read [VR README](https://github.com/MasonMorr19/BashTat-Palace/blob/main/app/vr-expanding-world/README.md). From repo root, run `cd app/vr-expanding-world` and `python -m http.server 8673 --bind 127.0.0.1` (Linux: python3 if needed). Open http://localhost:8673/; WASD, N/P, T, E are documented controls. Use its offline preparation control and test a reload with network unavailable.
- Use the existing public speech and character rig guidance; exact new source/rights review required for any clip. If testing a draft branch, pin the commit and run in an isolated checkout, do not overwrite the user’s active workspace. The Rider at the Edge and Night Train belong to #205 candidate; do not assume their code is in main.
- For an already-configured USB-debugging Quest test, the documented method is `adb reverse tcp:8673 tcp:8673` followed by the same URL in Quest Browser. Device must be connected, awake and authorized; actual headset performance and Touch controls are separate checks.

**Diwa ng Tahanan**
- Read [app README](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/app/README.md). Work from reviewed source notes in TAHANAN Vault. Keep its existing YAML type, cat, tl, en, verified and Relations structure; add a local draft association separately before touching its master notes.
- In an isolated checkout use `python tools/vault_health.py`, `python app/build_data.py`; use Windows app/run_browser.bat or Linux `sh app/run_browser.sh` for the normal app. These are documented rebuild steps and can rewrite generated app files, so do not run on the original vault without preserving it.
- Test existing app/tests/test_app.py and documented offline smoke tests in the relevant app README/workflows; preserve distinction between private and --public build variants. Use the existing public export privacy checks; additionally inspect the proposed public artifacts manually for names, private notes, progress, unlicensed pictures and media. Do not run audio generators as part of a build.

**Minimum verification matrix for a candidate**

| Gate | Evidence needed |
|---|---|
| Source | Exact word ID/form/sense/source reference, native review explicitly marked, no invented translation |
| Scene | Safe spawn, complete route, selectable anchor, no clipping, visible exit; unhinted recall, wrong answer/retry and optional skip |
| Data | Unique IDs, links resolve, revision matches, invalid JSON rejected, no vault mutation, local-only progress |
| Accessibility | Keyboard, touch, labels, focus, reduced motion, sufficient contrast, captions, no audio dependency |
| Offline | Cold start and cached re-open under intended offline behavior; no unexpected remote requests; asset hashes match |
| Real device | Desktop and low-power laptop; actual phone; actual Quest Touch and PS4 separately, with duration and frame-time evidence |
| Media / privacy | Visual/audio source and permission ledger, no unlicensed or private content, no account keys; caption-only if unknown |
| Learning | Record delayed active retrieval and transfer to another cue; no promise of efficacy from simulated tests |
| Review | Exact commit, CI result, manual limitations, small independently reviewed PR, rollback route; owner decides merge |

Historical snapshot: #205 candidate desktop/simulated/Python checks 215/215 (physical Quest/native language not verified); #206 13/13 desktop browser checks; #207 4/4 GitHub checks for documentation draft. These numbers describe earlier work only; check the current head and main before any merge. Do not interpret simulated controller success as hardware validation.

## 10. Single shared handoff for Claude, Qwen, Codex and Hermes

Use independent lanes only when useful. A solo exploration does not need the six-agent approval cycle. Do not contact services or install external skills just because a reference suggests it.

- **Qwen (research):** confirm source forms/senses and appropriate regional context with primary evidence, flag contradictions and uncertainty, source asset rights. Optional original image prompts. No private data or provider spending.
- **Claude (scene/script and production):** select one example in section 3; preserve source text, produce four storyboard beats, cue/interaction table, minimal graybox manifest, exact recording reuse check, review flags and sound-layer plan. Keep language/audio pending until an appropriate human reviewer and owner approve. Offer a credit estimate only if new audio is necessary.
- **Codex/Dot (implementation and verification):** map the proposed IDs to the correct current repository schema, build one isolated desktop/mobile pilot, test current runtime entrypoint and offline behavior, save reproducible QA and current commit. Connect to native Godot/Quest only as a later measured step.
- **Peace Bot/Barış and optional Kimi/Sauna:** independently examine cultural framing, sourcing, or unresolved questions; their output is an input to a human decision, not automatic permission or fluency verification.
- **Hermes / local workshop:** use explicit task packets and a single ordered review record. Copy only reviewed files between operating systems; confirm hashes and keep old copies until verified. Never publish a live task database, personal vault, broadcast keys, credentials or private recording.

**Copyable task brief**

> Build one isolated level candidate from section 3 of BLUE ATLAS · Build a memory level. First use the repository's current default branch as source of truth and pin its commit. Do not change main or the existing vault. Return a source ledger, stable IDs, four-beat storyboard, graybox with one interactive anchor, cue-hidden recall and retry, local-only review event, and keyboard/touch/mobile/offline tests. Report actual tests, failures and untested gates. No external installations, paid generations, private material, new network exposure or public deployment. Keep a public-safe candidate in a draft PR after scope approval; give a concise human-readable handoff.

**Acceptance for the first level:** one word, one coherent image, one reachable anchor, one correct independent recall plus meaningful retry, one future rehearsal, one clean exit, one documented source. Only then increase complexity: 3–7 anchors → connected route → animated resident → geographic district → short film. The goal is a world a learner can remember from the inside.

---

Maintainers: keep this handbook byte-identical at the two repos' docs/blue-atlas-level-building.md paths, with one revision/date. If the other repo is not yet updated, note the pending sync in the PR. The BashTat G-G experiment folder is the canonical source of the two browser demos. Use the current branch or PR links until merged; do not assume draft code is on main.
