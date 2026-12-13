# Bashkir palace: voice and ideas (December 2026)

This repo is the **workshop** for new Bashkir work. The app you use stays in
[Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary)
(`bashkir_memory_palace_enhanced_app/`). Tools made here write into that app.

## 1. A real Bashkir voice

| | gTTS (before) | Meta MMS Bashkir (now) |
|---|---|---|
| Language | Russian voice reading Bashkir | trained on Bashkir |
| ә ө ү ҙ ҫ һ ҡ ғ ң | not in Russian, said wrong or skipped | all in its alphabet |
| ё щ | yes | missing: swapped to йо, ш (loanwords only) |
| Needs internet | every time | once, to download the model (about 145 MB) |
| Licence | Google terms | CC BY-NC 4.0 (study use) |

`tools/bashkir_voice/make_audio_bak.py` reads every Bashkir text in the app's `data/*.json`
(and Bashkir lines in the code), leaves out Russian glosses and English, and records each one
once into `audio_bak/<md5>.mp3`. The app plays that clip first and falls back to gTTS only
when there is none. About 1,475 texts, roughly an hour on a laptop CPU, and it can be stopped
and started again: finished clips are skipped.

It also writes `audio_bak/letters.html`: each special letter with up to four words to hear it in.
Listening is the test, because Whisper barely knows Bashkir and cannot score these clips.

### The sounds, in one line each
- **ң** is the "ng" of English *sing*, the same sound as Tagalog **ng** (*ngayon*, *ang*).
  Tagalog lets it start a word (*ngiti*); in Bashkir native words it comes inside or at the end (*таң*, *ҡараңғы*).
- **ҙ / ҫ** are the two English "th" sounds (*this* / *thin*), rare among Turkic languages.
- **ҡ / ғ** are made further back in the throat than к / г.
- **ә ө ү** are front vowels, **ы** a back one: vowel harmony keeps them apart in one word.

## 2. Ideas carried over from earlier conversations

From the Tahanan project (Tagalog palace) and the earlier Bashkir apps, to choose from:
- **Nested hearth**: Bizhbulyak → Ufa → Bashkortostan, home rings around the learner.
- **Four Birds** (Ibn Arabi) as the frame for the loci, already in the app.
- **River spine** Ağiźel → Kama → Volga, shared with the Tatar palace (to verify on a map).
- **Roots are places, suffixes are visitors** (Bruno's "adjective subjects"): a root stays at its station, case endings arrive as figures.
- **Hand of five / door every tenth** station markers, so you always know where you are.
- **Sesen and kubair**: the oral poet and the verse form as the palace's storytellers; **shezhere** (family trees) as a room.
- **Ural-batyr** epic room, already in `data/ural_batyr_epic.json`.
- **Lanterns, not streaks**: progress lights up gently and never nags.
- **Twin stations with the Tatar palace**: the same word in Bashkir and Tatar side by side, with the sound bridge (Bashkir һ ↔ Tatar с, Bashkir ҫ ↔ Tatar с; to confirm in two sources).

Unverified items are marked as such; confirm each in two independent sources before it goes into the app.
