# BLUE ATLAS · Mind Mesh — R Research Lab
## Manual-edit handoff · v1.0 draft · 31 December 2026

**Status:** proposal only. No R pipeline, packages, repository changes, new data downloads or cross-OS connectivity are claimed to be installed or verified by this document. the curator is the curator; edits and releases are manual.

### 1. The big idea

Obsidian is the library, Python prepares the existing application data, R measures and explains the evidence, and the Memory Palace makes the knowledge walkable. R is neither another AI agent nor a replacement for Godot, Claude, Codex, or existing vocabulary builders.

```
Public original GitHub repositories + curated local sources
     -> read-only exports (CSV/TSV/JSON, source references)
     -> ThinkBook Fedora: R research analysis
     -> local report + proposed study cards/markers
     -> the curator reviews in Obsidian or Workbench
     -> approved manual edits in source notes / existing builders
     -> BashTat / Diwa / other offline learning experiences
```

ThinkPad = main driver, presentation, audio and VR; ThinkBook Fedora = compute and manual edits; Sabrent = portable archive and verified receipts; HP Stream Lubuntu = lightweight study/seed node, not heavy research compute. R analysis should work even without the agent board. Never sync private vaults or push a dataset just because it is publicly visible.

### 2. Two direct Ethernet bridges: proof first

See [Ethernet bridge laboratory](ETHERNET-BRIDGE.md). Both Windows–Windows and Windows–Linux tests are required. A physical 1 Gbps link is not throughput. Windows ↔ Windows passed both source-bound directions: 8/8 pings, 0% loss, 1–3 ms. Cross-OS testing is pending; file-transfer throughput has not been measured. Real addresses, device identifiers and transfer evidence stay local. Do not interrupt existing work or configure networking automatically.

### 3. Repository map (verified public, non-fork originals)

Scope: GitHub owner MasonMorr19. Search and accessible-repository lists were combined, then GitHub repository metadata checked for public visibility and fork=false. Eleven originals were confirmed; Turkic-Languages-Audio-to-Text-Transcription is a fork and excluded here, as are private repositories and external reference projects. Public visibility does not establish redistribution permission. No books, private notes, personal records, broadcasts or audio need to be copied.

| Repository | Observed source or project function | First R question / deliverable |
|---|---|---|
| [BashTat-Palace](https://github.com/MasonMorr19/BashTat-Palace) | Four Minds; app/data/&lt;language&gt;/lexicon.json and examples.json; explorer/data.js; net/bashtat_net.json; tools/readme_counts.py; VR map source register | How much vocabulary is connected to example sentences, exact recordings and specific rooms? Per-language coverage table, missing-ID list and graph summary. |
| [Diwa-ng-Tahanan](https://github.com/MasonMorr19/Diwa-ng-Tahanan) | TAHANAN Vault; tools/vault_health.py; tools/saksi/make_corpus.py; _data/tatoeba/tags.tsv; app/build_data.py | Which grammar themes and dialogue intents need more examples or review? Frequency, word-pair, note/link/station counts and gaps. |
| [Basqort](https://github.com/MasonMorr19/Basqort) | README.md, BASHKIR_APP_SUMMARY.md; cultural locations and learning method; voice planning tools | Measure whether cultural terms have locus, source and pronunciation evidence; propose missing study hooks without generating new voices. |
| [Bashkir_Dictionary](https://github.com/MasonMorr19/Bashkir_Dictionary) | FINAL_INTEGRATION_SUMMARY.md; dictionary, bilingual audio, SRS, semantic network, four-bird memory framework | Compare dictionary entries, source references, relations and audio coverage; distinguish inferred and verified relations. |
| [Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary) | bashkir_memory_palace_enhanced_app; Ufa memory palace and storymap; Basqort README identifies this as its app home | Reconcile shared IDs/overlap with Basqort and Bashkir_Dictionary without merging them. Produce crosswalk and duplicate/conflict report. |
| [tatar-memory-palace](https://github.com/MasonMorr19/tatar-memory-palace) | Tatar Vault (master); tatar_db.json; tools/vault.py; vocab/expressions/media/stations | Count coverage of inflected forms, room connections, media references and review status; validate vowel harmony with existing grammar engine rather than inventing rules. |
| [Journey-To-The-West-Memory-Palace](https://github.com/MasonMorr19/Journey-To-The-West-Memory-Palace) | README, docs/PLAN.md, docs/LOCI.md, data/story.json, data/readings.json, data/friendship.json | Which characters, parts, tones, readings, locations and practice activities connect? Build a documented station matrix and a route schematic; no copied modern editions. |
| [World_Live_TV](https://github.com/MasonMorr19/World_Live_TV) | README; static/channels.json; caption/models.json; caption_worker.py; user-authorized loopback captions | Measure caption latency, WER/CER and model coverage using short original or rights-cleared clips only; compare source vs reference independently of translation. Never capture broadcasts by default. |
| [War-Studies](https://github.com/MasonMorr19/War-Studies) | Public repository metadata and standalone war_studies_v2.html | Non-operational historical and social research only: peace processes, diplomatic events, dates, source uncertainty. Build a chronology with citations and contextual questions; exclude tactical, weapons and harm-ranking analysis. |
| [Tatar_ASU](https://github.com/MasonMorr19/Tatar_ASU) | Public class-resource repository with three reference PDF file listings; contents not inspected | Bibliographic register only (title/edition/source/access/rights). Link to authorized study sources, no extraction, republishing or redistribution of full copyrighted material. |
| [Fall2020](https://github.com/MasonMorr19/Fall2020) | README identifies Fall 2020 classes; root schedule image and empty test file; schedule not opened | Optional study-methodology timeline using user-approved, non-sensitive course metadata only; no personal schedule extraction or publication. |

Priority: BashTat + Diwa first (shared language/audio coverage); then Bashkir lineage and Tatar; then Journey and caption benchmarking; historical and bibliography metadata last. Keep all 11 distinct, even where one inherited another's structure. This is not an instruction to modify all eleven now.

### 4. What today's repositories already establish

BashTat README reports 161,260 voice clips, 1,733 pictures and a graph of 11,215 nodes / 20,785 edges. The counts script derives the table from local files and generated app data. Four languages in its study app, five in the VR dialogue drafts including Tagalog. Do not treat clip counts as verified pronunciations or distinct vocabulary counts. Diwa README reports 2,431 notes, about 30,600 links, 182 stations, 9,381 tagged sentences; the Saksi corpus section reports 9,379 nonempty analyzed sentences. These are published README snapshots, not a fresh local recount. R should explain denominators and differences instead of forcing totals to match.

The public BashTat operational guide already proposes the R/Obsidian worker and explicitly calls it future work. The V58 map source register documents mapped geometry and stylized interpretation. The Diwa builder reads the vault and writes generated app files; the health checker validates frontmatter, duplicate names, note links and graph traversal. The existing tools remain authoritative; R independently reads approved exports and compares findings.

### 5. Shared research contract

A small CSV (UTF-8, quoted text, no row-number column) with stable IDs and source references, using explicit columns:
- repo, revision (Git commit SHA), record_id, language, locus_id, scene_id, line_id, text_exact, gloss, source_ref, rights_status, review_status, audio_id, audio_status
- For graph edges: repo, revision, from_id, to_id, relation, evidence_ref, confidence/review_status.
- For geography: place_id, latitude, longitude, CRS, source_ref, documented_or_simulated, date, license. Keep separate from fictional routes.
- For speech tests: sample_id, exact reference, hypothesis, language, provider/model/version, elapsed_ms, audio_duration_ms, rights_status, review_status. Private reference recordings stay on the local device; do not sample broadcasts.
- Namespace stable IDs by repository; represent missing with NA, never empty strings meaning "approved". Track source hash and export date in a separate manifest. Preserve exact text, normalize a separate analysis field (Unicode NFC), and do not strip Bashkir/Tatar letters, Tagalog stress marks, Turkish dotted/dotless I, punctuation or Chinese characters indiscriminately. Count tokens as pieces, not meanings. Unknown rights/review remains unknown.
- Every report includes input SHA-256, repository revision, method, denominators, warnings, R sessionInfo(), and the exact command used. Keep raw data read-only; write outputs into a dated run folder. Reports may identify gaps, not automatically correct texts, claims or source data.

### 6. First manual run in R

After the bridge tests, on Fedora check `R --version`, `Rscript --version` and existing package availability. Start in base R (no installs) on a small synthetic CSV, then a rights-reviewed manifest of actual project IDs. Later use jsonlite for JSON, quanteda for Unicode-aware corpus frequency (test each language), igraph for graph analysis, sf with QGIS for verified geography, and Quarto for reproducible reports. Install only what is required, one step at a time; use a dedicated project library/renv after checking versions. Never run an agent-generated shell command without reading it.

Suggested local project layout (new separate folder, not a public repo or master vault):
```
Mind-Mesh-R/
  README.md
  input/      # approved exports, read-only by convention
  scripts/    # manually reviewed .R scripts
  reports/    # dated CSV, PNG, Markdown or HTML
  manifests/  # versions, input hashes, licenses
  proposals/  # unapproved change requests, never master data
```

Example: save a small vetted export as input/coverage.csv with the shared contract's repo, language, record_id, audio_status columns. The block is illustrative; it is not run yet.

```r
d <- read.csv("input/coverage.csv", fileEncoding="UTF-8",
              colClasses="character", na.strings=c("", "NA"))
stopifnot(all(c("repo","language","record_id","audio_status") %in% names(d)))
stopifnot(!anyNA(d[c("repo","language","record_id")]))
stopifnot(!anyDuplicated(d[c("repo","record_id")]))
d$status <- ifelse(is.na(d$audio_status), "unknown", d$audio_status)
counts <- as.data.frame(xtabs(~ repo + language + status, data=d))
print(counts)
dir.create("reports", showWarnings=FALSE)
write.csv(counts, "reports/coverage-counts.csv", row.names=FALSE, fileEncoding="UTF-8")
capture.output(sessionInfo(), file="reports/session-info.txt")
```

Before any real run add fixtures with known answers (including duplicates, Unicode, missing status, invalid-language labels); confirm expected failures and exact count. In actual iterations use versioned/datetime output directories so prior results are preserved.

### 7. Copy/paste manual prompts (give agents narrowly scoped input)

**A — R researcher / environment preflight**

> Work locally on the Fedora ThinkBook. Read this handoff and confirm the actual host, R/Rscript versions, RAM, free storage, existing project library and whether an approved small CSV can be read. Check bridge test receipts independently; do not claim connectivity from link speed. Propose the minimal project folder and a base-R reproducible coverage report on synthetic test rows. Explain each line for a beginner. Plan first; do not install, edit a repository or run any network service until I approve. Return commands, expected outputs and a test plan.

**B — BashTat / Diwa source inventory**

> Read only the verified source files at the selected Git revisions, plus existing builder/health-check documentation. Export a narrow CSV of approved IDs, language, locus, exact reference, source, review and audio availability. Match audio only by exact text and stable ID. Compare counts to tools/readme_counts.py and tools/vault_health.py; explain any differing scope or denominator. Do not run write-mode builders, inspect personal notes or generate audio. Use synthetic fixtures first; return field mapping, one table/plot and ten highest-priority learning gaps, not hallucinated counts.

**C — Older Bashkir and Tatar projects**

> Inspect Basqort, Bashkir_Dictionary, Bashkort_Dictionary and tatar-memory-palace as separate source repositories. Prepare a source crosswalk for dictionary/locus/recording IDs and graph relations. Count exact-match overlaps, unresolved duplicates, missing pronunciation/source status and possible reusable review prompts. Preserve multilingual characters and original records. Treat the current vault and existing grammar engine as authority; no automatic merges or invented translations.

**D — Anthropologist, historian and cultural geographer**

> Analyze only curated source metadata from Diwa, BashTat, Journey-To-The-West and the historical repository. Build a research question, observation table (event/place/theme/date/source/uncertainty), transparent coding guide, numerical summary and a small cited narrative. Distinguish documented evidence from interpretation, fictional staging and proposed scenes. Include missing voices and alternative explanations; frequency is not cultural truth. For War-Studies analyze reconciliation and diplomacy only, not operational conflict details. Tatar_ASU and Fall2020 contribute bibliographic or user-approved non-sensitive metadata only. Do not extract full books or private schedules. If geography lacks verified coordinates, mark unknown. Produce one approved-for-review knowledge-card proposal per theme, not a new level.

**E — Transportation Audio and World Live TV**

> Read the approved BA-PILOT-001 line manifest and rights-cleared test manifest. Create a table of exact line IDs, speaker, intended cue/scene, slot, review state, recording state and five independent sound layers: dialogue, vehicle, environment, interaction, human detail. Identify reused exact lines and pending audio, not paid generations. For caption research, compare a short authorized reference set to local ASR hypotheses with WER/CER, latency and drop rates, separated by language/model. Preserve the original text and report sample size and limitations. No listener, broadcast recording, spending, or production edits. Propose a study cue and marker only as a draft.

**F — Spatial research / QGIS**

> After the coverage pilot, use sf on a rights-reviewed small point/line dataset from existing BashTat V58 sources and Diwa map references. Validate CRS and coordinate ranges, identify duplicated/missing place IDs, map authored versus documented geography separately, and export an annotated plot plus a GeoJSON only when geometry and rights are verified. A fictional time-compressed jeepney/tricycle/train journey must not be passed off as an actual route or timetable. Do not rebuild maps or modify the Palace.

**G — the curator's manual edit / Claude–Codex handoff**

> Read the R report and its input manifest. For one selected problem, explain what it means, give a proposed change, cite evidence, show exact old/new content or a small patch and the verification command. Do not edit the master vault, app data or GitHub, and never mark linguistic signoff based on R. I will review the proposal, make the edit manually on Fedora, run existing builders/tests for the affected repository, and mark the outcome as verified only when proven. Prepare a short changelog entry distinguishing measured findings, approved edits and untested concepts.

### 8. First milestone and release gate

One research packet, one synthetic bridge transfer, one R table, one plot, one manual improvement to propose. That is the first win. Reuse the original 19-line fictional jeepney pilot for a focused, meaningful test if the exact approved draft is available; only classify draft vs recorded vs human-verified states, never infer linguistic approval from counts. Link a small reviewed finding back to an Obsidian note or gameplay marker. Do not change existing Palace worlds. Only after approval and normal repo tests may a sanitized reproducible script/report be considered for a draft PR. Never commit private data, keys, unpublished recordings or material with unclear rights.

### 9. Sources and learning references

- [BashTat README](https://github.com/MasonMorr19/BashTat-Palace/blob/main/README.md) · [Counts script](https://github.com/MasonMorr19/BashTat-Palace/blob/main/tools/readme_counts.py) · [BLUE ATLAS workflow, section 6](https://github.com/MasonMorr19/BashTat-Palace/blob/main/docs/blue-atlas-agent-workflow.md#6-future-research-lab) · [Map source register](https://github.com/MasonMorr19/BashTat-Palace/blob/main/app/vr-expanding-world/MAP%20SOURCES%20V58.md)
- [Diwa README](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/README.md) · [Health checker](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/tools/vault_health.py) · [Saksi corpus builder](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/tools/saksi/make_corpus.py) · [App builder](https://github.com/MasonMorr19/Diwa-ng-Tahanan/blob/main/app/build_data.py)
- [Basqort README](https://github.com/MasonMorr19/Basqort/blob/main/README.md) · [Bashkir Dictionary integration summary](https://github.com/MasonMorr19/Bashkir_Dictionary/blob/main/FINAL_INTEGRATION_SUMMARY.md) · [Tatar README](https://github.com/MasonMorr19/tatar-memory-palace/blob/master/README.md) · [Journey README](https://github.com/MasonMorr19/Journey-To-The-West-Memory-Palace/blob/main/README.md) · [World Live TV README](https://github.com/MasonMorr19/World_Live_TV/blob/main/README.md)
- Official [R manuals](https://cran.r-project.org/manuals.html), [quanteda](https://quanteda.io/), [sf](https://r-spatial.github.io/sf/), [Quarto R](https://quarto.org/docs/computations/r.html).
- Repository metadata and source paths were inspected on GitHub on December 31, 2026. Record actual checkout commit SHAs and exact local input file hashes before executing any analysis. The README figures above are source-reported snapshots, not newly measured lab results.

**Closing principle:** R helps us ask better questions about our knowledge, while people decide its meaning. A result becomes a learning experience only after thoughtful review.
