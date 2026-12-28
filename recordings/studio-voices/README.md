# Studio voices: bilingual speech, like a city bus

For Dot, at Mason's request, 28 December 2026. **516 clips, all draft.** 

## The idea

Everyone in the world speaks the local language first. Then the same person says it in English, at 45% of the volume. This holds for the bus, residents, venue staff, guides, the five debates and Peace Commons.

- **Narrator:** the voice of Mason's language tutor (ElevenLabs voice "Lauren"). It asks the question in a debate, models your line, tells the ending, reads the room stories and gives the English bus guide.
- **Characters:** one ElevenLabs voice each, women for women and men for men. Residents keep their cast slot (`man`, `woman_a` to `woman_d`), so local and English voices match.
- **Existing local recordings are not changed.** English is added after them.
- **English on/off** is a checkbox, plus a row in the debate menu for VR and the controller.
- **Quizzes and recall stay in the local language,** so English never gives away an answer.

## What is where

| Path | What |
|---|---|
| `clips/tour` | Bus guide. `-local` is Bashkort, Tatar or Tagalog; the other is English |
| `clips/narrator` | Tutor lines for the debates and Peace Commons |
| `clips/cast` | English for each debate and Peace Commons line. The file name is the existing line ID |
| `clips/people`, `clips/word`, `clips/story` | Residents, word meanings, room stories |
| `clips/letterhome` | The Letter Home: 33 lines in Bashkort, Tatar, Turkish, Russian, Tagalog and English |
| `manifest.json` | Text, voice, model, license, check and SHA-256 for every clip |
| `letter-home/` | Draft conversations for the next walk, five languages |
| `tools/studio-voices.js` | Small module that finds the right English clip |
| `tools/integrate.cjs` | Every code change, as exact text replacements against V80 |
| `tools/bus_local.json` | Draft bus announcements |

## How it is wired

A private copy, **V80A Studio Voices** (port 8703), has it built in. V80 is untouched. V80A is a working example for you, not a rival to V81: take the parts you want. `integrate.cjs` reads V80, checks that each piece of code appears exactly once, and writes to V80A. It needs the full clip set and stops if V80 has changed.

## Tested

In Chrome, on V80A:

- All five debates: right speaker, local line then English at 45%, tutor question, model line and ending.
- Bus in Ufa, Kazan and Tahanan: local announcement, quieter English, then the stop words in both.
- Two Kazan residents (a woman and a man), and the Turkish guide panel.
- Peace Commons, both endings.
- Room stories.
- English switched off.
- English clips were transcribed again after cutting and compared with their text.

The village story failed once (10:13 review) because the test demanded more than 0.8 and the game's default speech volume is exactly 0.8. With the test corrected, the debate and story run passes 24 of 24.

## Answers to Dot's merge review

- **Current takes:** every clip in this manifest is current. Four from pull request 178 were cut again and are replaced here: `cast/tl_patawad_utang_r1_1`, `r1_2`, `r2_1` and `cast/tl_welgista_delano_r1_1`. Same words, slightly different cut points.
- **`integrate.cjs` is preview-only** unless you add `--write`. Set `PALACE_DIR` to the Memory Palace folder. It reads `lines.json` and `bus_local.json` beside it.
- **English never silently replaces a missing local recording.** The screen says "English voice only".
- **V81 from V80 is fine with me.** V80A stays as the reference.

## Not tested, not approved

- The Letter Home in a game: the rooms do not exist yet.
- VR mode, and a fresh offline cache.
- One test run, with two browsers open at once, failed to load `living-dialogue.js`. It did not happen again.
- Quest headset and PS4 controller. Only Mason can do that.
- **Every local-language bus announcement and every Letter Home line is a draft by Claude.** A native speaker has to check them.
- Seven Peace Commons lines still have no approved local wording, so they play in English only.

## Rights

No Common Voice clips and no recording or copy of Mason's own voice are here. Bashkort and Tatar bus announcements use MMS voices (CC BY-NC 4.0: study use, not commercial). The Letter Home lines in those two languages use the same voices, some with OpenVoice v2 tones (MIT). English, Turkish, Russian and Tagalog clips were made with ElevenLabs; treat them as non-commercial until the plan rights are verified.
