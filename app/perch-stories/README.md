# Perch stories

A walk through one real place, told aloud, where each word is something you can see.
**First level: The Rider at the Edge**, the Salawat Yulayev monument in Ufa.

## Open it

| You want to | Do this |
|---|---|
| Play, edit, or walk in 3D and VR | Double-click `ufa_salawat/Play and edit.bat`, or run `python ufa_salawat/studio.py` |
| Play the picture version only | Open `ufa_salawat/index.html` |

![The rider, the lookout, the path and the boy with the quray](ufa_salawat/preview.jpg)

## Hear the narrator

The Bashkort voices, music and sounds are here. The narrators are not: they are Microsoft voices, and the right to publish
them is not confirmed. Until you make them, the narrator's words are on the screen. To make them on your own computer:

```sh
pip install edge-tts numpy      # ffmpeg is needed too
cd app/perch-stories/ufa_salawat
python make.py                  # needs the internet once; takes some minutes
```

## Change it

- **Narrator and music:** choose them on the Story page. Andrew, Ava or Christopher; The Letter Home, Four Birds or the palace room.
- **The narrator's words:** the Edit page. The narrators speak the new line in about half a minute. "Undo my last change" brings the old one back.
- Bashkort words are locked, because they have recordings.
- New lines go to Microsoft's free voice service, so write nothing private.
- Without the app: edit `level.json`, then run `python make.py lookout` (or another room).

## The sound of the level

| Layer | Where you hear it |
|---|---|
| Narrator | Close to you, the same everywhere |
| Bashkort words and sounds | From the thing itself: the horse, the bench, the boy's quray |
| River, square, storm wind | From their own places, louder or softer in each room |
| Music | Around you, and it steps back when someone speaks |

## How it is made

| File | What it does |
|---|---|
| `level.json` | The story: every line, word and sound |
| `make.py`, `make_music.py` | Turn it into audio |
| `studio.py` | The small local app for editing. Only this computer can reach it |
| `index.html`, `scenes.js` | The picture version |
| `vr.html`, `vr/` | The 3D and VR version: place, sound, walk |
| `curator.js`, `helpers.js` | The curator's rules and its 63 first drafts |

Tests: `node --test ufa_salawat/tests/test_curator.js`, `python ufa_salawat/tests/test_studio.py`,
`node ufa_salawat/tests/play_vr.mjs`, `node ufa_salawat/tests/headset_vr.mjs`.

## Know before you rely on it

- Tested in Chrome on Windows and with a pretend headset. **Not yet tested in a real headset.**
- No native speaker has checked the Bashkort. The sound hints are rough on purpose.
- Answers and ideas stay in the browser. The editing app answers only this computer.
- Voices, models and limits: [CREDITS.md](CREDITS.md).
