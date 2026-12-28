# Recording plan: original dialogue for the Memory Palace VR app

Written 2026-12-27. Every line is our own writing (the Living Dialogue Recording Kit plus new lines below). Nothing is taken from the internet. The older Conversations room (app/data/shared/talks.json) uses sentences with Tatoeba source ids; this plan does not reuse them.

## What the repos already have
- BashTat-Palace main: offline voice tools that use Meta's MMS voices (facebook/mms-tts-bak, -tat, -rus, -tur; licence CC-BY-NC-4.0, so study use only, not commercial). A Tagalog MMS voice (facebook/mms-tts-tgl) exists with the same licence but is not wired in yet.
- tools/listen_check.py scores how well a clip matches its text (offline forced aligner). tools/loudness.py evens out volume between languages.
- VR lab V32 (feature/vr-civic-venues-v32-20261226): the 42 residents speak text only; no dialogue audio loader yet. The streets voices branch plays word clips through a word-audio.js map, which is the pattern a dialogue loader can copy.
- V32's README says its public edition holds no recordings or private audio. Putting a real person's voice in this public repo is the owner's choice.
- World_Live_TV records nothing by design. Its speech models (GigaAM for Bashkort and Russian, Whisper small for Turkish and Tagalog) can double-check a take by transcribing it.

## Voice options
A. The owner records the lines in their own voice (or a native speaker who agrees in writing). Most natural and fully his. Needs a quiet room and any USB mic or phone. Bashkort and Tatar lines still need a native check first.
B. Offline MMS voice (run record_dialogue.bat). Free, no account, rights are clear for study use. One voice per language, so the driver and the guide sound alike, and it can stress words wrongly. The voice itself runs at 16 kHz, so files are saved at 24 kHz but sound no richer. Good as a placeholder until A replaces it.
C. Both: MMS placeholders now, each replaced by a human take later. The manifest records which voice each file has.

## Files and naming
- Masters: recordings/dialogue/<voice>/<lang>/<id>.wav, where <voice> is offline, elevenlabs or own (ba, tt, tl, tr, ru), mono, 48 kHz, 16-bit PCM, about 0.3 s silence before and after, exact filename from the manifest.
- Game copies (later): app/vr-civic-venues/sound/dialogue/<lang>/<id>.ogg, encoded from the masters, listed in sw.js so they work offline.
- Never overwrite vocabulary clips in palaces/*/audio_*.

## Marking a take recorded
Each manifest entry gains: status (missing, recorded, reviewed), voice (offline:mms-tts-<code>, elevenlabs:<voice>, own, native), recorded_on, listen_score (from listen_check.py), reviewer. A line counts as reviewed only after a native speaker confirms it. The game plays recorded or reviewed takes and shows the caption with "no recording yet" for missing ones.

## Order
1. Session 1: Tatar tour-bus scene (12 kit takes) plus 3 new memory-stop lines. See session-01-script.md and session-01-manifest.json; run record_dialogue.bat.
2. Session 2: the same scene in Bashkort (12 kit takes plus 3 new memory-stop lines). See session-02-script.md.
3. Session 3: culture, practice, tea and shop in Bashkort and Tatar. Sessions 4, 5 and 6: all kit lines in Tagalog, Turkish and Russian.
4. Sessions 7 and 8: the walk itself, in Tatar and Bashkort (narrator lines and three residents). See session-07-08-script.md.
5. Session 9: duets, two voices in conversation. See session-09-script.md. `offline/duets/twin_tongues.wav` is the finished scene.
6. Session 10: әйтеш 1, a verse duel, honey or chak-chak. See session-10-script.md.
7. Session 11: әйтеш 2, the made voice: can a voice made by a machine carry a heart? See session-11-script.md.
8. Session 12: balagtasan 1, Ang Utang, in Tagalog: Laguna, the year 900. The Laguna Copperplate is history; the speakers and their words are invented. See session-12-script.md.
9. Session 13: story 1, the flute, in Bashkort: a traveler finds an old quray and lives its maker's life. See session-13-script.md.
10. Session 14: balagtasan 2, wait or walk out, in Tagalog: Delano, September 1965. The strike is history; the speakers and their words are invented. See session-14-script.md.
11. Session 15: the trial, people on trial, in three languages: a stranger accuses in Tatar, a beekeeper answers in Bashkort, a witness speaks Tagalog, and a child asks the last question. See session-15-script.md.
12. Session 16: story 2, the traveler, in Tatar: by the Volga, summer of 922. The embassy is history; the speakers and their words are invented. See session-16-script.md.
13. Session 17: the seven Peace Commons lines that were captions, in Tatar and Bashkort. See peace-commons-lines-draft.md.

**Not checked by a native speaker:** the seven Peace Commons lines of session 17 (`peace-commons-lines-draft.md`) were recorded from the draft wording, by the owner's choice.

**The cast.** Every offline MMS voice is male, so `voices.json` says which voice each character has: women and the child get a tone that comes with OpenVoice v2. Look a character up there before recording, and add new ones there. Play the take in `offline-timbre/<lang>/` when there is one, else the one in `offline/<lang>/`.

Finished scenes are in `offline/duets/`, and `TRANSCRIPTS.md` has each one in English. After adding a scene, run `python tools/scene_transcripts.py`; a test checks it. `offline-timbre/<lang>/` holds takes given another tone with OpenVoice v2 (MIT), so that three speakers of a debate do not share one voice.

In sessions 9 and later, `duets` in the manifest gives the order of the takes; a list inside it is said by all at once. Some Tatar speakers use a second offline voice (Kiraminev/mms-tts-tat-tatartts-120m, CC-BY-NC-4.0), so that two Tatars do not sound like one.

Offline takes for the first six sessions (126) were made on 2026-12-27: `python tools/record_dialogue.py recordings/session-0N-manifest.json` makes the missing ones. Offline speech recognisers read them back; no native speaker has checked them yet.
