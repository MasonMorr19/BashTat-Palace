# ba-ufa-tree-study: one word, one tree

**Status: draft, separate from the main app.** Built from section 3A of `docs/blue-atlas-level-building.md` (branch `dot/blue-atlas-level-building-handbook`, commit 9578eb4e4).

**Goal:** remember **ағас** (tree) from a picture, and tell it apart from stone.

## Open it
Open `index.html` in a browser. It needs no install and no internet. Arrow keys or W A S D walk. Drag to look around.

## Source ledger
| Item | Source | Still to check |
|---|---|---|
| ағас = tree | `net/bashtat_net.json`, id `ba:ағас` | Fluent speaker |
| "also wood" | VR README, attributed recording table | Fluent speaker |
| Anchor `ufa_salawat:path` | BashTat Net: ағас is in the *path* room of Perch `ufa_salawat` | Nothing |
| Place | Imagined study path | It is not a map of Ufa |
| Book in the branches | Invented memory picture | It is not a Bashkir custom |
| 3D scene | Original, made by `source/tree_level.py` | |
| Textures in the four pictures | MapSynth materials in the repo | Licence as in the repo |
| Sky in the four pictures | Poly Haven `kloppenheim_06_puresky`, CC0 | |
| 3D engine | A-Frame / three.js copy already in the repo, MIT | |

## Tests
`python3 tests/test_level.py` writes `evidence/qa.json`. It ran in headless Chrome on Linux, with phone and laptop sizes simulated.

**Not tested:** a real phone, Quest, the PS4 controller, a screen reader, a fluent speaker, or whether anyone remembers the word a week later.

## Rebuild
    blender --background --factory-startup --python source/tree_level.py -- --repo REPO --out scene
    (copy assets/still.jpg into scene)
    node source/build.mjs --repo REPO --scene scene --out .

## Notes for Dot / Codex
- `level-draft.json` follows the handbook's draft format. I added `net_id` and the scene file's SHA-256.
- Visits are saved only in the learner's browser, under `blue-atlas:ba-ufa-tree-study:r1`, as independent, hinted or missed.
- Review steps are 0, 1, 3, 7, 14 and 30 days. A hint or a miss brings the learner back the next day.
- Next: map these events to Hearth & Thread (#206), then try the scene on a real Quest.
