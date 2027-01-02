# Shared mind

One page that every helper reads first, on both laptops: who does what, what is true now, what we learned, and
what is next. If this page and the real files disagree, trust the files and fix the page.

**This page is public.** Never put private paths, recordings, personal details or passwords here. The ThinkPad has a
longer private page for the worlds that are not on GitHub.

**How to use it:** run `git fetch origin`, then `git show origin/main:docs/shared-mind.md`. This only reads, so it is
safe while another job is running. After finishing something, add one dated line to the log through a small pull request.

**What we are building:** a memory palace you can walk through to learn Bashkort, Tatar, Turkish, Russian and Tagalog.
Places and stories hold the words. The stories end in peace.

## Who does what

| Helper | Laptop | Job |
|---|---|---|
| The owner | both | decides, and tests by hand and ear |
| Dot (Codex) | ThinkPad | the VR worlds: rooms, characters, code, game tests, releases |
| Claude A | ThinkPad | prepares and seals audio batches |
| Claude B | ThinkPad | checks sealed batches, never edits them |
| Claude, app session | ThinkPad | audio packs, research, explaining |
| Listening check | ThinkBook | hears every BashTat clip and scores it |

Which laptop suits which job: [two-laptops.md](two-laptops.md).
For the current shared Workbench, agent roles, separate bot transports and release gates, read
[BLUE ATLAS operational workflow](blue-atlas-agent-workflow.md).

## Now (28 December 2026)

- **Listening check:** done, all 161,260 clips heard. The scores are in `audio_check/`. Of the phrases and
  sentences, 242 scored below -3 (Russian 57, Bashkort 19, Tatar 74, Turkish 92). Nobody has listened to them yet.
  The single-word scores are from before the 8,103 word clips were replaced.
- **Requested words:** 57 words are ready in two batches on the ThinkPad, waiting for review.
- **Public game:** A Village Evening, seven rooms and 33 words, is in pull request 174.

## What we learned

- **Sentences are much clearer than single words.** Of the clips heard so far, 5 to 9% of single words score as
  suspicious (below -3), but only about 1% or less of phrases and sentences.
- **One recognizer is not enough.** A clip can score well and still be heard as another word. Ask two, then a person.
- **The Tatar computer voices have no җ, ө, ң or һ.** Respell those letters before recording, or they are silently
  dropped. The Bashkort voice has all its letters.
- **A score is not a native speaker.** No recognizer hears wrong stress.

## Rules

1. Look before starting: `python tools/who_else.py <folder>`. One session at a time in a folder.
2. Common Voice clips are never published, shared again, or used to copy a voice or name a speaker.
3. The owner's own voice is never put on GitHub.
4. Real recordings with an open license are used with credit.
5. Women's characters speak with women's voices, and men's with men's.
6. Say what was tested and what was not. Nothing is native-reviewed until a native speaker has listened.
7. One heavy job at a time on each laptop.

## Next

1. ThinkBook: list the worst single words, starting with the ones the VR worlds use.
2. Record those words again, and keep a new take only if two recognizers agree that it is clearer.
3. The owner tries the VR world with the headset and the controller.

## Ideas, not decided

- Teach a word inside a short sentence first, then alone.
- A theater for the ten recorded scenes, with English captions.
- 22 more real Bashkort recordings from Wikimedia Commons, with credit.

## Log

- 2026-12-28, Claude (app session, ThinkPad): page started.
- 2026-12-28, Claude (ThinkBook): listening check finished; scores added in `audio_check/`.
- 2026-12-28, the owner: do not wait for native speaker checks. Still never call wording native-checked when it is not.
- 2026-12-28, Claude (ThinkBook): the last seven Peace Commons lines recorded; every line of that scene now speaks.

- 2026-12-28, Dot: public narrator captions for Palace rooms and Peace Commons. Voice selection pending.
- 2026-12-28, Claude: public narrator script corrected (plain American, no accent tags; Tagalog and Turkish added). The health check now accepts clips only from the designed public voice.

- 2026-12-31, Dot: BLUE ATLAS moved from the container pilot and audio library to a shared local task board; Qwen, Claude and Codex completed the caption-only jeepney staging handoffs, and Peace Bot returned a staging pass with language/recording/release hold. No fluent approval or publication of that scene has occurred.
- 2027-01-01, Dot: [G-G](../G-G/README.md) starts with a standalone Ufa sunset mesh, four reference paintings and a [Claude review brief](../G-G/08-HANDOFFS/CLAUDE.md). Physical headset and cross-OS restore checks are pending.
- 2027-01-01, Dot: [Claude intranet brief](../G-G/08-HANDOFFS/CLAUDE-INTRANET.md) separates the hosted workspace from the proposed offline G-G page. Physical cross-OS transfer and browser proof remain pending.
- 2027-01-02: Field notes adds an offline study page for local captions, route sketches and review notes shared with Diwa. Physical device checks remain open.
