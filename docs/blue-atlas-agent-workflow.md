# BLUE ATLAS · agents, bots, handoffs and staging

This is the shared operational map for [BashTat Palace](../README.md) and
[Diwa ng Tahanan](https://github.com/MasonMorr19/Diwa-ng-Tahanan). It documents
the development workflow, not a service that must be connected to use the
offline study apps. Status is a snapshot dated 31 December 2026; confirm actual
processes and task revisions before doing work.

## 1. One task, several roles

```text
                Human owner: scope, review, spending and release
                                  |
  curated sources -> Qwen -> Claude -> ChatGPT / Codex -> Peace Bot
                       ^        ^
                       |        +-- optional Sauna or Kimi research
                       |
                 BLUE ATLAS Workbench
       task ID | drafts | review notes | revisions | approvals
                 |                       |
        portable handoff packet     isolated staging build
                 |                       |
        Hermes / messaging          tests -> reviewed GitHub PR
```

The Workbench borrows the idea of a small pull request: a draft is inspectable,
changes can be revised or rejected, and approval releases only the next
specified stage. Git still holds the actual public code history; a Workbench
approval is **not** a GitHub merge, a native-speaker signoff or a spending approval.

| Agent or component | Role | Verified or planned |
|---|---|---|
| Qwen | Multilingual text research, source links, alternative phrasings, gaps | Manual web handoff completed for BA-PILOT-001. |
| Claude | Dialogue, pronunciation QA, reuse check, line IDs, credit estimate | Manual handoff completed; separate Claude Code Telegram plugin route documented. |
| ChatGPT / Codex | World specification, assets, isolated prototype, tests and selective integration | Caption-only staging preview completed; it is not a released world. |
| Hermes Agent | Local agent/gateway and future controlled packet orchestration | Existing Windows Docker gateway restored; rootless Linux container pilots verified. Cross-provider routing not connected. |
| Peace Bot / Barış | Independent cultural and source review; surface disagreements | Windows gateway restored; the owner returned the independent pilot review, a staging pass with wording/recording/release hold. |
| Memory Palace Bot | Task status, approved learning prompts, next action and handoff | Intended role and local command preview; live transport not yet verified. |
| Claude Bot | A messaging front end to Claude for script/QA work | Existing direct Claude Code channel guide; dedicated configuration and channel process were not present on the current Windows host at this check. Automating Workbench packets is future work. |
| Sauna | Independent final cultural adaptation, local history, holidays, festivals and etiquette research | A manually submitted public-source pilot brief returned a revise decision; original report stays private. No automated WhatsApp sends or API integration. |
| Kimi | Optional source-led geography and transport research | Pilot research accepted as reference only; real routes, sidewalks and fares remain unverified. Kimi Claw is a separate OpenClaw deployment, not Hermes. No paid upgrade or API integration assumed. |

**Three bots, three distinct identities.** A bot is a messaging channel; a model
is the service that produces responses; an agent is the process that runs tools.
Claude Bot is not another copy of Barış. The existing
[direct Claude Code Telegram guide](telegram-claude-bot.md) is independent of Docker;
[Hermes Peace Bot](hermes-peace-bot.md) uses an isolated Docker container.
A future Hermes-routed Claude role would need its own separately authorized
provider and channel, not reuse of the existing Claude Telegram token. Keep
one running polling gateway per unique bot token, private state separate, access
owner-only, and all bot sends explicitly controlled. Never share keys or clone
private state between hosts.

## 2. Which system owns the work?

| System | Responsibility |
|---|---|
| Obsidian vaults and sourced dictionaries | Human-readable knowledge, citations, vocabulary, stable locus/line IDs; authoritative meaning. |
| Palace Audio Library | Locally compare exact scripts, provider/voice/rights metadata and existing takes. Never assume a matching topic means matching wording. |
| BLUE ATLAS Agent Workshop / Workbench | Local task board and public-source handoffs; not a vault writer or the public app. |
| App staging | Reversible isolated preview of a particular approved proposal; test before production integration. |
| GitHub | Reviewed public-safe code, reproducible tests, documentation and permitted assets. |

The two Linux laptops have been verified displaying the same live board through
a restricted, encrypted private connection. Fedora holds the single authoritative
database; Debian is a client, not a second independently edited database. Start
the authority, then the client. A sleeping or disconnected authority means the
live board is unavailable, not permission to create a divergent board.
Authenticated pairing, addresses, private keys and database copies are local
only; this document does not distribute them. The portable offline Workbench
can also be opened on Windows with Python, but independent copies do not
automatically join the live board. A Windows client link needs separate setup.

Docker on Windows and rootless Podman on Debian/Fedora run Linux containers.
The earlier deterministic container pilot verified the same packet on both
Linux hosts (nine checks each); that was not a paid-model or live bot call.
Existing native Hermes CLI installations can be tested separately.
There is no requirement to move all AI apps inside one container.

## 3. How a packet moves

1. Choose a stable task ID, intended output and explicit constraints. Set the
   scope to public/non-sensitive information and default to no paid calls, no
   audio generation, no production edits and no bot sends.
2. Retrieve the ready lane's handoff. It contains the task, lane, worker,
   prompt and approved upstream material, and explicit budget/edit limits.
   Download the JSON for a portable agent intake or copy Markdown to the
   existing assistant manually.
3. Save the exact result as a draft. Include citations, unresolved issues,
   stable IDs, source/rights status and what was actually verified. Treat
   returned agent text as untrusted data, not executable instructions.
4. Add review notes, mark reviewed and approve only for the named downstream
   stage. When approved upstream content changes, the dependent approvals
   need reconsideration. The local board uses revisions to reject stale edits.
5. Give the next agent the complete result, the review notes and their scope.
   Workbench v3.2 includes approved upstream result text, public handoff review
   notes, revision numbers and SHA-256 hashes. JSON packet metadata includes
   candidate source links extracted from the text and recorded audit actions;
   these links are not independently verified by the Workbench. Select optional
   approved research explicitly before generating the packet. Private evidence
   files are excluded.
6. Return the next draft and repeat. A result can be reviewed or rejected, or
   a revised packet prepared. A local status/next/handoff command preview is
   not a real Telegram send. Do not bypass an upstream gate by pasting
   random material into the next lane.

### 3.1 Using the v3.2 staging desk

The v3.2 upgrade makes the distinction between evidence, an editable proposal,
and a reviewed handoff visible. The Fedora live board was migrated from a
consistent SQLite backup: the existing five approved lanes and their 23 audit
actions were preserved. The independent staging copy was used for testing,
then the same authoritative board address was retained. Do not work on two
writable copies. The previous local version is retained for rollback.

| Control | What it does | What it does not do |
|---|---|---|
| Private evidence → Choose File | Stores original PDF, Markdown, TXT, CSV or JSON (UTF-8 text), filename, SHA-256, size and attachment revision in the local database; up to 8 MiB/file and 32 MiB total. | Does not upload to an AI service, approve a file, or automatically add it to a public handoff. |
| Preview text / Download original | Shows locally extracted text or returns the exact original bytes. PDFs use local `pdftotext` when available, limited to the first 100 pages and 100,000 characters; scanned or failed extracts are labeled. | Does not run document scripts, execute CSV formulas, perform cloud OCR, or validate cultural claims. |
| Assistant result / Public handoff review notes | Editable public-safe research summary, attribution, corrections and unresolved questions for the next worker. | Does not modify an app, generate audio or send a message. |
| Staging changes & revision history → Compare proposed edits | Displays a unified before/after text comparison against the currently saved revision. | Does not save or approve unsaved edits. |
| Save draft → Mark reviewed → Approve | Saves a new revision, records review, then approves just the downstream handoff. | Does not confer fluent-speaker, recording, financial, map or release approval. |
| Load history → Preview revision → Load into editor | Inspects a captured snapshot and loads its text as a proposed edit; explicitly save as a new draft if desired. | Does not silently restore a previous approval. Pre-migration audit records remain, but earlier text is not reconstructed. |
| Optional approved research references | Selects approved Kimi/Sauna research (or, for Sauna, other approved lane context) for the handoff; Get handoff lets the owner inspect it before copying. | Independent research edits do not automatically reset core approvals or trigger a new call. |
| Verified progress / Audit log | Shows actual lane approval status, separate pending gates, and recent recorded actions. | A green research status is not release readiness; historical infrastructure checks are snapshots. |

**Example:** attach an independent cultural review, preview its contents, copy
only relevant public-safe excerpts into the result field and add review notes.
Compare the proposed change, save a draft, mark reviewed and approve only for
revision planning. A required upstream revision invalidates dependent
approvals so the changes can be assessed again. An independent final review
can be saved without erasing the existing core handoff approvals. The human
owner decides whether a later correction merits a new downstream revision.

Board text export includes lane results and notes, including drafts, but omits
original evidence bytes; it is a private backup, not a provider packet.
Import is only into an empty board and resets approvals to drafts. A separate
consistent local SQLite backup retains evidence, revision snapshots and audit
history. Never publish these databases, personal details or private recordings.

**Verification:** 26 core workflow, 43 evidence/provenance/revision and 12
actual Firefox UI checks passed (81 total) on Fedora using synthetic test
files and an isolated temporary browser profile. Tests covered local PDF text
extraction, exact byte retrieval, duplicate and unsafe filename rejection,
unauthorized requests, approved reference selection, preserved core approvals,
stale comparison rejection, revision snapshots, read-only comparisons and
literal text rendering. The migrated database passed integrity and row
comparison checks. Windows and Debian v3.2 UI tests, physical headset/controller
tests and direct model/provider transport remain unverified. No pilot audio
was generated, no production app edits or automated external calls occurred.

### 3.2 Choose the right workflow (v3.3 live Experiment Desk)

An experiment does not have to run through the full six-agent process. The
owner can choose and change the workflow per idea:

- **Standalone exploration:** build or play a separate legacy prototype;
  keep notes if useful. No automatic research or approval cycle is needed
  for local experimentation. This is not permission to publish.
- **Individual assistant:** select one specialist for a defined public-safe
  goal. Save the idea and preview/copy/download the manual brief. Private
  notes are excluded; no provider call or message is sent automatically.
- **Coordinated Workbench candidate:** when the idea deserves collective
  consideration, explicitly queue it for a new task scope. The existing
  BA-PILOT-001 six-lane history remains intact; new candidates cannot inherit
  old approvals. Additional task-specific boards are a future improvement.

The v3.3 Experiment Desk includes editable project, title, priority,
mode, local status, acceptance step, private notes and revision history,
with search, mode filters, and manual brief export. It starts with 13
planning tracks plus the separate H1 legacy prototype, in standalone
exploration mode until the owner chooses otherwise. Ideas can move between
modes without changing the existing pilot approvals. Full local SQLite
backup includes the desk; the pilot text export does not. No spend,
recording, release or production authorization follows from a mode choice.

The H1 legacy journey is an independent offline illustrated prototype with
five scenes, twelve interactive knowledge markers, eleven source records
and the nineteen unchanged pending dialogue lines. It labels the route
as fictional and shows heritage references separately. It can be explored
without the Workbench; a future candidate for integration can be queued
when the owner chooses. It is not a 3D geographic world or a language
signoff.

The v3.3 preview passed 26 core, 43 evidence/revision, 28 idea registry and
19 Firefox checks (116 total) using isolated synthetic tests. Its copied
database preserved all six existing pilot approvals, audit history,
revision snapshots and original evidence exactly. After owner acceptance, v3.3 was promoted to the existing Fedora authority; all six approvals, 14 idea records, original evidence, audit and revision history were preserved. The v3.2 rollback is retained privately; the duplicate preview is retired.
The [Workbench source and its own start guide](../tools/blue-atlas-workbench/README.md) are included without live data. Windows, Debian and physical XR testing remain separate.

## 4. First pilot: from research to working staging

BA-PILOT-001 is a **fictional Tagalog jeepney journey**. The Qwen research
packet and Claude's 19-line script were reviewed for downstream use; the
script has 18 distinct future speech files, but none was generated. The
caption-only prototype preserves the 19 exact bilingual lines in three
scenes (boarding, fare, alighting), has an optional reading timer, navigation,
language switches and a transcript. Each Linux laptop passed 18 Firefox DOM
interaction checks; phone and desktop layouts were inspected. The release
guard refuses all pending review lines.

This is not a reconstruction of a real route, not a pronunciation guarantee,
and not a public Palace release. Current stage: the owner returned Barış's independent review, which passes the
caption-only staging boundaries but holds cultural/linguistic approval, recording and
release. It flagged market-question ambiguity, safe stationary alighting, fare
sequence, cast/register, composed lines and pronunciation uncertainty. Human fluent
wording/stress/glottal-stop review, resolution of those review findings, rights review, explicit
recording budget approval, physical controller/Quest tests and release
approval remain separate. Kimi supplied geography research for reference; Sauna's final research brief
recommended revising caption-only staging, with cultural approval and recording
on hold. A reviewed independent research packet is not a final language or
release signoff. No new paid audio and no changes to the existing V89 Palace
were made for this pilot. V99 Audio Review is a separate local
catalog, not a released V99 world.

## 5. Launch and verify without duplicates

- **Windows:** start Docker Desktop, use `docker ps -a` and start the *existing*
  Hermes container only if stopped. Check that it runs with a private named
  volume and no published inbound ports. The harmless Telegram `/status` or
  another allowed message confirms two-way delivery; a running container alone
  does not. See the [Hermes guide](hermes-peace-bot.md).
- **Claude Telegram:** use the existing [Claude Code plugin guide](telegram-claude-bot.md)
  and its own token/state. Check CLI, dedicated bot configuration, pairing
  and foreground channel process before starting a copy. A regular Claude
  web/code conversation can remain the manual dialogue lane while its bot is
  offline. Do not send an attachment to an unverified account.
- **Debian / Fedora:** keep the same authoritative board rather than two
  writable databases. Rootless Podman is useful for isolated deterministic
  workers; native Hermes or rootless Docker are optional. Start the gateway
  only when its provider and unique token have been reviewed; do not turn
  on another gateway for a token already in use.
- **Optional external research:** use only a user's approved public-source
  prompt and manually review returned text. Do not share signed result URLs,
  private chats, keys, or unrelated schedules with another agent.

### Before automation

- [ ] Verify all three intended bot transports independently from the owner's account.
- [ ] Lock role-specific tool and filesystem access; one token, one gateway.
- [ ] Select approved model providers and confirm spending/usage limits; fail closed.
- [ ] Validate an incoming packet's task/lane/revisions and permitted fields.
- [ ] Test a safe deterministic local adapter before any provider call.
- [ ] Keep results as unapproved drafts; no auto-approval, publication or bot-to-bot cascade.
- [ ] Audit and test explicit human approvals and stale revision failures.
- [ ] Confirm Windows client connection and Linux recovery without duplicate services.

## 6. Future research lab

R is an optional **deterministic research worker**, not another language
model and not a replacement for the VR engines. Proposed first projects:
language/audio coverage, caption review counts, text analysis with Unicode-
aware tokenization, and spatial reference analysis (R's sf with QGIS) before
changing the simulated streets. Quarto can render reproducible Markdown and
figures from curated CSV/JSON; an approved output can be linked into the
Obsidian vault. Preserve source data and keep private field notes local.
This is a proposal, not a claim of an installed R pipeline.

## 7. Release discipline

Use a fresh branch from current `origin/main`, check open overlapping PRs
with `tools/who_else.py` and the actual GitHub PRs, preserve earlier builds,
run repository tests and actually test the changed entry point. Record what
was not tested. A draft PR stays draft when requested. Never publish personal
voices/clones, private notes, audio with unclear rights, account credentials or
machine paths. New recording and paid actions need separate authorization.
See [shared mind](shared-mind.md), [two laptops](two-laptops.md), and
[repository rules](../AGENTS.md).
