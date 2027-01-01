# BLUE ATLAS — Unified Agent Workbench v3.3

A lightweight, offline-first **creative review desk** for the multilingual
BashTat and Diwa memory palaces. The owner chooses the right amount of
review for each experiment. It is not a hosted service, automatic AI router,
game engine or production publication system.

## Start locally

Python 3 with its standard library is the runtime dependency; no model API key,
subscription or database server is required. Open a terminal in this folder.

Linux:
```sh
python3 coordinator.py --db local-data/workbench.sqlite3 --port 8796 serve
```

Windows (Python installed):
```powershell
py -3 coordinator.py --db local-data/workbench.sqlite3 --port 8796 serve
```

Open **http://127.0.0.1:8796/** in a desktop browser. The server binds only
to loopback with host/origin checks and a per-process local session token.
This clean checkout creates an empty local board, not the author's live
database, six approvals, or private connection. Historic project checklist
entries refer to previously documented pilot context, not fresh tests of your
device. Do not expose the server publicly. Keep a single authoritative local
database; establishing a shared client connection is separate, authorized work.

Optional example backlog initialization (only if the idea desk is empty):
```sh
python3 seed_backlog.py --db local-data/workbench.sqlite3
```
For Windows use `py -3`. This reads the included public planning examples.
Do not seed over an existing idea desk.

## The three ways to work

1. **Standalone exploration.** Save an idea with its project, title, goal,
   priority, status and optional notes. Explore a separate prototype without
   an assistant or full review cycle. "Prototype ready" is not release approval.
2. **Individual assistant.** Select a specialist, save the public-safe scope
   and acceptance step, then preview, copy or download a manual brief.
   Private local notes are excluded and nothing is automatically sent.
3. **Coordinated Workbench candidate.** Queue the idea for a deliberately
   scoped future review. A new candidate does not inherit any existing task's
   approvals. The current implementation has the fixed BA-PILOT-001 six-lane
   board and a separate candidate queue; independent task-board creation is
   future work. Change modes or defer the idea at any time.

The Experiment Desk stores changes as versioned local snapshots. Search and
filter the backlog, inspect history and choose a different mode without
changing the existing pilot lane approvals. The default example planning
tracks are exploratory, including a standalone heritage-prototype record.

## Coordinated pilot board

The six specialist roles are Qwen (language), Claude (dialogue/audio planning),
ChatGPT/Codex (world engineering), Peace Bot (independent cultural review),
optional Kimi (geography) and Sauna (final cultural/historical context).
The core lane dependencies enforce reviewed upstream material; optional
research must be selected explicitly in the handoff preview.

- Attach private evidence (PDF, Markdown, UTF-8 TXT, CSV, JSON, 8 MiB/file /
  32 MiB total). Originals are stored as bytes with SHA-256, filename, timestamp
  and lane revision. Local PDF text preview requires `pdftotext`; if absent or
  extraction fails, the original remains and the UI says so. No document
  scripts, CSV formulas or cloud OCR execute.
- Review/copy only public-safe material into Assistant result and handoff review
  notes. Compare proposed edits before saving. Save draft, mark reviewed,
  approve for downstream use. Inspect or load previous revision text into
  the editor; it won't restore an old approval.
- The handoff contains approved public text, review notes, revisions and
  checksums, source-link candidates and recorded action history. It excludes
  original private evidence. Preview first; manually copy or download the
  packet only when appropriate.
- Changing necessary upstream text reopens dependent lanes. Optional independent
  research no longer resets the core handoffs. These statuses are research
  and staging approvals, not fluent-speaker, recording, spending or release approvals.

## Privacy, backups and upgrades

The local SQLite database contains text, original evidence bytes, idea notes,
audit entries and revision snapshots. **Do not commit or publish it.**
The pilot text export excludes original evidence and the Experiment Desk;
it includes drafts, so keep exports private. Import is only into an empty
pilot board and resets approvals to drafts. For a full local backup:
```sh
python3 coordinator.py --db local-data/workbench.sqlite3 backup --output local-data/backup-new.sqlite3
```
Use a new filename. A backup contains private files; keep it local and private.
Upgrade through a separate staging copy, verify row counts/checksums, then
switch the single live board only after owner acceptance. No automated
provider calls, bot messages, recording generation, paid actions or live
world changes are performed by this app.

## Tests and boundaries

From this directory:
```sh
python3 test_workbench.py
python3 test_v32_evidence.py
python3 test_v33_ideas.py
python3 test_v32_browser.py
```
The first three use synthetic temporary SQLite data; the fourth uses a
disposable Firefox profile and loopback test server. `pdftotext` and Firefox
are needed for the full local test suite. On Fedora v3.3 passed 26 core +
43 evidence/revision + 28 idea + 19 Firefox checks (116 total). Windows,
Debian v3.3 UI, physical Quest, controller and direct assistant transports
are separate unverified gates. The H1 legacy world can run independently
and is not bundled with the application source.

On Windows 10 the core, evidence and idea checks pass (27 + 43 + 28, 31 December
2026). One problem was found and fixed there: the page was read without naming
its text encoding, so · and → showed as stray symbols. The Firefox checks were not run.

See the [shared BLUE ATLAS operations guide](../../docs/blue-atlas-agent-workflow.md)
for roles, history, handoff protocol and research/release discipline. The
public source directory deliberately contains no live database, private
PDF, keys, account data, captured voice recordings, private pairing details
or host-specific desktop shortcuts.
