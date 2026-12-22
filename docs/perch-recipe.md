# The Perch recipe: how to make a room

A **locus** is a big place (Ufa, Kazan). A **Perch** is one real small place inside it where the
eagle lands: an arena, a university, a restaurant, a mosque, a bridge. It does not have to be a
city. Inside a Perch you zoom in, room by room, the way the eye moves from far to near:

| | Room | Diwa stair | What it shows |
|---|---|---|---|
| 🦅 | **Eagle's eye** (Бөркөт күҙе / Бөркет күзе / Kartal gözü) | I · To Be | the whole place from above: "This is …" |
| 🚪 | **Gate** (Инеү / Керү / Giriş) | II · To Live | how you get in: doors, tickets, the queue |
| 🛤️ | **Path** (Юл / Yol) | III · To Think | what you pass on the way in |
| ❤️ | **Heart** (Үҙәк / Үзәк / Merkez) | IV · To Imagine | why people come here |
| ✋ | **Close-up** (Яҡындан / Якыннан / Yakından) | V · To Reason | one small thing you can touch |
| 👂 | **Listen** (Тыңла / Тыңла / Dinle) | VI · To Understand | stop and listen: the sounds of the place |
| 🔭 | **Lookout** (Күренеш / Manzara) | VII · To Intend | step back, see it whole, end on a peace word |

**Each room = one scene + 3–4 words + 2 sentences.**

1. **Scene** (as in Diwa ng Tahanan's stations): `imago` what you see, `statue` who is there,
   `action` what they do. The painter (`tools/paint/make_prompts.py`) paints exactly this.
2. **Words**: 3–4 words you would really meet in that room, in the language. Each one must be in
   the open dictionary or the palace words; if not, give it a `gloss` and say where it comes from
   (`gloss_src`).
3. **Sentences**: the script writes the pattern sentence ("Бында X, Y һәм Z бар." / "Монда … бар."
   / "Burada … var."; "Был — <name>." in the Eagle's eye) and finds the shortest real sentence
   (Tatoeba / FLORES+) that uses the most of the room's words, with its link. If a found sentence
   only looks like it uses the word (өҫтәлгән 'added' is not өҫтәл 'desk'), list it under `avoid`.
4. The **Lookout** always ends on the peace word: тыныслыҡ / тынычлык / barış.

Facts about the place go in `facts` (our own words, two sources; one source goes in `unsure`).

Write the hand parts in `app/data/<palace>/pook.json`, then run

    python tools/build_perches.py

CI runs it with `--check`. Old three-room places keep their rooms as Gate / Heart / Lookout
(their pictures are still named entrance / centre / view) until their other three rooms are added.
Turkish places live in the Türkiye Vault: write the same hand fields in a `pook/` note's Properties,
then `python tools/turkish_vault.py build` (it calls the Perch builder; senses in `_data/gloss.md`).
