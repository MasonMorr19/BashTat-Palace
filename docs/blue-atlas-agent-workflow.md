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
| Sauna | Optional independent public-source research from its WhatsApp/web companion | Existing external conversational service; manual import only; no WhatsApp automation or account connection. |
| Kimi | Optional independent research, exploration of Kimi Code/Claw | Web account route available; agent capacity and plan limits vary. Kimi Claw is a separate OpenClaw deployment, not Hermes. No paid upgrade or API integration assumed. |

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
   Current manual handoffs require notes to be included explicitly; the
   fuller BA-PILOT-001 Peace packet incorporated the approved revisions,
   review notes and result hashes. Automatically embedding complete review
   history and source references in all new packets is a proposed improvement.
6. Return the next draft and repeat. A result can be reviewed or rejected, or
   a revised packet prepared. A local status/next/handoff command preview is
   not a real Telegram send. Do not bypass an upstream gate by pasting
   random material into the next lane.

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
and not a public Palace release. Current stage: the owner returned Barış's independent review, which passes the\ncaption-only staging boundaries but holds cultural/linguistic approval, recording and\nrelease. It flagged market-question ambiguity, safe stationary alighting, fare\nsequence, cast/register, composed lines and pronunciation uncertainty. Human fluent\nwording/stress/glottal-stop review, resolution of those review findings, rights review, explicit
recording budget approval, physical controller/Quest tests and release
approval remain separate. No new paid audio and no changes to the existing
V89 Palace were made for this pilot. V99 Audio Review is a separate local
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
