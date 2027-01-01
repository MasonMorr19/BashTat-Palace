# The Stone below Toratau: staging

**Status: staging only.** Plain shapes, standing places and four beats for one word: **таш** (stone), Bashkir. It is not a lesson yet and is not in the app.

![Plan and four beats](staging.jpg)

**The idea:** the stone and the hill have the same shape. They come from one function in `stone_stage.py`, so they always match. Turn the stone over and the word is on its underside. Lay it down and the word is hidden. The stone never leaves its place.

| Beat | Stand at | What happens |
|---|---|---|
| 1 Arrive | gate | The hill is ahead. |
| 2 Notice | near | The stone sits under the hill in one line of sight. |
| 3 Act | close | Turn the stone. Picture and word face you. |
| 4 Recall | close | It lies flat again. The learner spells the word. |

## Facts and inventions

- **Word:** `ba:таш`, "stone/rock", in the BashTat Net. It is already in the *heart* room of the Toratau Perch. A fluent speaker has not checked it.
- **Hill:** based on published figures for Toratau (about 1 km by 850 m, 200 m high, even slopes, loose stone at the foot). It is drawn about 25% steeper so that its outline is clear. It is not a survey or a map.
- **Invented:** the path, the gate, the boulder and the matching stone. They are not a real site or a Bashkir custom.

## Files

- `stone_stage.py` builds everything. `stage.glb` is the scene (19,698 triangles, 59 objects).
- `staging.json` holds the standing places for the lesson page.

## Still to build, after the staging is approved

1. Real materials, grass and light
2. The stone's turn in the lesson engine (it can only raise water now)
3. Lesson text, letter tiles and wrong answers
4. Inspect: cold, gritty stone to rub, a knock to hear. The word has a computer voice.
5. Phone and laptop tests, then the app

Not tested in the lesson page, on a phone or on a Quest.
