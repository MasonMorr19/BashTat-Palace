# 🚪 Places to play

Small browser places that follow one method: word → mental image → place → action → recall → return
(see [the level handbook](../../docs/blue-atlas-level-building.md)). Plain HTML and JavaScript, no build step, no network.
Open `index.html` through `BashTat.bat`, or with a double-click.

| Folder | What it is |
|---|---|
| `street/` | Draw your own street, get seven places, hang seven words there, walk it, and walk it again with the words hidden |
| `ride/` | The Long Railway on a map: ten cities, a moving scene in the train window, one word at each stop |
| `levels/` | The two first levels of the handbook: ағас on the Ufa path, tubig at a market |
| `tea/` | The word for tea in 230 languages, each with its source, eight short journeys and a game |
| `books/` | Six talking picture books in one player: watch, read along, or listen |
| `shared/` | The drawing kit, the recall engine (`recall.js`), the silent clock (`voice-clock.js`), the coastline |
| `packets/` | The level packets, in the handbook's draft format |
| `local/` | **Ignored by Git.** The owner's private recordings. Without it the books and the railway run on a silent clock, with captions |

## Privacy

- `street/` keeps streets in the browser's own storage. Its Content Security Policy allows no connections.
- `tools/serve.py` gives files from `local/` only to this app's own pages, never to another website.
- `tests/test_places.py` fails if a sound file or a private folder is ever added here.

## Return visits

After 1, 3, 7, 14 and 30 days. Practice on the same day doesn't move the date; a hint or a miss brings the word back tomorrow.
It is a starting guess, not a proof of memory.

## Not checked yet

Native speakers, a real phone, a Quest, a screen reader.
