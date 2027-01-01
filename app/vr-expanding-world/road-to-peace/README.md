# The Road to Peace · a BashTat Net journey

> һыу → су → su. *Water* in Bashkort, Tatar and Turkish. One sound changes, and you can read three languages.

A night road through real words. Every star in the sky is one of the 11,215 entries of the BashTat Net. You walk eight gates, learn by ear, follow real links between words, and end at peace: **тыныслыҡ · тынычлык · barış · мир · kapayapaan**.

## Play

- **On its own:** double-click `index.html` in this folder. Press **F** for full screen. It works with no internet.
- **Inside the VR world:** start the world as its README says, then choose a **Road to Peace** lantern. One stands beside the first path in each city and one in each of seven palace rooms (the Night Train has no room yet), and there is a button in *Streets & learning*.
- **PS4 controller, on a computer:** ✕ choose, △ next, □ hear it again, ○ or Options menu, left stick or arrows to move between lanterns, L1 and R1 to step through them, right stick to look, R3 to look back. Press any button to wake it, and click the page once for sound. *The Rider at the Edge* uses the same file.
- **Headset:** connect it by link cable or Air Link and press **Enter VR** in Chrome or Edge. A headset's own browser opens VR pages only from `localhost` or an `https` address.

Mouse, touch, or keys: **1–8** choose a lantern, **Enter** next, **R** hear again, **C** centre, **M** sound, **Esc** menu.

## The colour key

🟨 Bashkort · 🟩 Tatar · 🟥 Turkish · 🟦 Russian · 🟧 Tagalog · 🟪 a place. Each lantern also says its language in words.

## The eight gates

| Gate | You learn | Its palace room |
|---|---|---|
| 1 Шүлгәнташ, Crow's Archive | three Bashkort words, by ear | Shulgan-Tash, Lookout: йондоҙ |
| 2 Казан | their Tatar cousins | Kazan, Eagle |
| 3 İstanbul | their Turkish cousins | Bosphorus Terrace |
| 4 Ике Фонтан | the sound rule һ → с → s, used on a new word | Two Fountains, Eagle |
| 5 Ağrı Dağı | false friends: ейән is a grandson, yeğen a nephew or niece | Sermenevo, Gate: ейән |
| 6 Ночной поезд, the Night Train | Russian words with Turkic cousins: туман and duman, деньги and тәңкә, кирпич and kerpiç | none yet |
| 7 Ямантау | real links, and a place where two unlinked words meet | Yamantau, Eagle |
| 8 Тыныслыҡ | recall, the S-L-M root, and peace in five languages | A Village Evening, Lookout: йондоҙ and тыныслыҡ |

Each open gate offers *See its palace room*, and the lantern in that room leads back to the gate.

The word histories at the Night Train come from Wiktionary through the Net. They are marked "not verified" there, and no language expert has checked them.

Then **Fly the net** (about 650 words, each step a real link, with a compass to peace) and **Ride the jeepney**, a 19-line Tagalog talk where you choose the passenger's replies. Two casts, each with women and men, speak every line in Tagalog and English. Words come back for review after 1, 2, 4, 8 and 16 days. Progress stays in your own browser.

## Files

`journey.js` rules · `world.js` the 3D place · `game.js` play and controls · `sound.js` voices and soft sounds · `net-data.js` built data · `tools/build_data.py` rebuilds it · `../road-gate.js` the door to the VR world · `tests/` proof. See `ARCHITECTURE.md` and `CREDITS.md`.

## Tests

`node --test tests/journey.test.js` checks content and review days, `tests/gamepad.test.js` checks the PS4 buttons, and `node tests/gamepad.mjs <work folder> <port>` plays with a pretend PS4 controller. `node tests/play.mjs <work folder> <port> early` (then `late`, `side`, `phone`) plays the real page in Chrome, and `node tests/world.mjs <work folder> <port>` walks between the Road and the VR world. `node tests/headset.mjs <work folder> <port>` enters VR with a pretend headset and plays with its controllers; it cannot judge comfort. GitHub runs the first one through `tests/test_road_to_peace.py`.

**Not done yet:** no native speaker has checked the words or voices, and nobody has tried it in a real headset. Going between the world and the Road opens a new page, so a headset may ask you to enter VR again.
