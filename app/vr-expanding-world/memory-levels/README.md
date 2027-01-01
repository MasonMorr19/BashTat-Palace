# Words to touch, hear and taste

Open the palace and press **Touch and taste**, or open <http://localhost:8673/memory-levels/>.

- **The word table** (`things.html`): eleven things in five languages. Turn one, rub it, hear it, think of its taste, then hide the word and choose it.
- **Two short walks**: `ba-ufa-tree-study/` (ағас, tree) and `tl-market-water-jar/` (tubig, water). Press **Stop and inspect** after the word appears.
- **In the palace**: pick up an object with the grip button, or L2 + R2 on a PS4 controller. The app says the word. Then the object makes its own sound, and the controller buzzes if **haptics** is ticked (`../word-senses.js`). With no headset or controller, press **Feel and hear it** in the object panels.

## What is real and what is not

| Part | Source |
|---|---|
| Words and meanings | BashTat Net. Tagalog words are from Diwa ng Tahanan and are not checked by a speaker. |
| ағас, бал, икмәк | A real speaker: Borovi4ok, Wikimedia Commons (licences in `../real-speech-sources.json`) |
| Other words | Computer voice (MMS, CC BY-NC 4.0) |
| Pouring water and wind | Two real CC0 recordings ([media/SOUNDS.md](media/SOUNDS.md)) |
| ҡурай, kulintang, honey, crunching, the samovar and rubbing | Made by the browser in `senses.js`. They are not recordings or traditional music, and the page says so. |
| Objects | `../physical` (original work). The stone and the glass are drawn by `table.js`. |
| Short clips | Made in Blender with `tools/sense_clips.py` |

A phone cannot make a real touch or taste. Each thing says what a hand or tongue would meet, and **Try it for real** gives a safe thing to do. iPhones do not buzz from a web page. Progress stays in the browser.

Only **kulintang** has no voice on the word table. All missing words are in [Words to record](../../../G-G/05-AUDIO/WORDS-TO-RECORD.md).

The plan for five more walks is in [NEXT-FIVE.md](NEXT-FIVE.md).

## Add a thing to the table

Add one entry to `things.js`. Use a word and meaning that the Net already has. Put a picture at `media/ID.jpg`. Then run `python tools/build_vr_word_voices.py` from the repository root.

## Change or add a walk

Edit or copy a file in `tools/lessons/`, then, from `tools/`:

```
node build.mjs --lesson lessons/NAME.json --scene scenes/NAME --aframe-url ../../aframe.min.js --app yes --out ../NAME
```

`scenes/NAME/level.glb` comes from a Blender script such as `tools/market_level.py`. Do not edit the built `index.html` by hand.

## Test

```
python tools/test_table.py                     # with the app's server running
python tests/test_vr_memory_levels.py          # from the repository root
```

Not tested yet: a real phone, a Quest headset, a PS4 controller, a screen reader, or a fluent speaker.
