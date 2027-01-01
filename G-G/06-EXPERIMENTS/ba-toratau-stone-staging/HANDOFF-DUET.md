# Handoff to Claude Duet: build the таш walk

**Start from:** branch `claude/ba-toratau-stone-staging`, draft PR #213. The staging is done. The owner asked Duet to do the rest.

**Read first:** `README.md` and `staging.json` here, then `app/vr-expanding-world/memory-levels/README.md`. Use the `memory-level-builder` skill.

## Keep

- The stone and the hill come from the one `shape()` function.
- The word is on the underside of the stone. The stone turns and is laid back. It never leaves its place.
- The learner stands on one line with the stone and the hill.

## Do, in this order

1. **Scene:** copy `stone_stage.py` to `memory-levels/tools/stone_level.py`. Add real materials, grass and warm light. Smooth the blocky pale patches on the hill. Export `level.glb` and `still.jpg` to `tools/scenes/ba-toratau-stone/`. Stay under 50,000 triangles and 130 draw calls.
2. **Turning:** in `memory-levels/tools/page.html`, the anchor can only raise water (`scene.water`). Add an optional `scene.turn` with the object `stone`, offset and angle from `staging.json`. Move it when the page is shown, and return it when hidden. With reduced motion, change at once. The tree and water walks must still pass.
3. **Lesson:** write `tools/lessons/ba-toratau-stone.json` from the tree example. `таш` has three letters, so add extra tiles and a fixed order that does not spell it. Meanings: stone, tree, hill. A wrong "hill" looks at the hill, a wrong "tree" looks at `contrast_pine`.
4. **Inspect:** rub with `surface: "stone"` and `Senses.grain(..., 'grit')`. The word's clip is `public-speech/ba/8bf3a4d27cd60e46e3923ad6367ba771.mp3` (computer voice, label it). Add a short knock to `senses.js` and label it computer-made.
5. **App:** build with `--app yes`, add a card to `memory-levels/index.html` and the files to `sw.js`, and raise the cache version in `sw.js` and `offline-cache.js` together.
6. **Test:** `test_level.py` on all three walks, `test_table.py`, `tests/test_vr_memory_levels.py` (add this walk to its list), `tools/check.py`. Look at the phone pictures.

If Blender is missing, `pip install bpy` works in Python 3.13. If that fails too, do steps 2, 3 and 4 with `stage.glb` and say that the final scene is not made.

## Rules

- Work on this branch or a new one from `main`. Draft pull request only. The owner merges.
- No paid tools, no uploads, no cloned voices, no private notes.
- The path, boulder and stone are invented. The word is not checked by a fluent speaker. Say both on the page.
- Report real test totals, and list what was not tested.
