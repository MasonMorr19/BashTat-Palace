# BLUE ATLAS · Graphics Integration Plan
**G-G workshop · 1 January 2027 · proposed and local only**

## Decision
Keep #205 Night Train + The Rider at the Edge as a feature integration and test milestone. Do not mix a graphics rewrite into that PR. Use the separate G-G graphics workshop to prototype assets and test visual fidelity/comfort. The public V64-era browser world, current private V88+ versions and future native work are distinct; do not replace one with the other or mistake a concept drawing for verified geography. Preserve #206 Hearth & Thread IDs, not any assumed equivalence between its vocabulary and Rider's words.

### Evidence we can build on
- [#205 unified-app draft](https://github.com/MasonMorr19/BashTat-Palace/pull/205), exact candidate 9342c5a18ca92b94aaa5388a023a17eac5be773f; includes #201 and the Night Train. GitHub tests and health 4/4; hardware and native speaker review still separate.
- [G-G four original mood studies](https://github.com/MasonMorr19/BashTat-Palace/tree/9342c5a18ca92b94aaa5388a023a17eac5be773f/G-G/02-WORLD-ART): Ufa, Kazan, Bizhbulyak, Pasig/Bulacan. Use these to establish light, atmosphere and silhouettes, not geography.
- [GG-001 Ufa at sunset](https://github.com/MasonMorr19/BashTat-Palace/tree/9342c5a18ca92b94aaa5388a023a17eac5be773f/G-G/06-EXPERIMENTS/ufa-sunset): existing GLB, Godot project, shader/shimmer toggle, Blender render script; experimental.
- [Graphics comparison checklist](https://github.com/MasonMorr19/BashTat-Palace/blob/9342c5a18ca92b94aaa5388a023a17eac5be773f/G-G/03-VR-GRAPHICS/README.md) and [character baseline](https://github.com/MasonMorr19/BashTat-Palace/blob/9342c5a18ca92b94aaa5388a023a17eac5be773f/G-G/04-CHARACTERS/README.md).
- [Hearth & Thread #206](https://github.com/MasonMorr19/BashTat-Palace/pull/206): stable seven Salawat room IDs, independent rehearsal and private recall data. This is the learning model, not a new renderer.

## Two experiences, one visual language
| Scene | Art direction | Learning / interaction |
|---|---|---|
| Road to Peace: Night Train (gate 6 of 8, Russian) | Blue-black outside; amber compartment light; readable three-dimensional lantern choices; distant moving landscape only when comfortable | Practice exact existing Russian/Turkic links, review caveats, stop/continue, and reach the final peace gate. This gate has no Palace room yet; do not claim a physical rail route. |
| Rider at the Edge | Ufa river overlook, strong sunset silhouette, real-scale stone/rail/bench, readable horse/guide; preserve seven stages and existing spatial audio objects | Look, listen, recall, choose; camera stays under user control. No forced head rotation. A safe exit and an accessible route back. |
| Shared hearth | Consistent lantern, threads, brass/stone/wood palette; color + text + icon, not color alone | Stable locus IDs; training route may be visible; independent recall hides it. |

## Six production phases
1. **Baseline / freeze (ThinkPad)**: keep a reviewed source commit and private build V88+ separate. Capture same camera/view at 720p and native desktop display; test Night Train, Rider, and return to Palace. Record asset count, shader/material count, frame-time distribution, dropped frames, memory and input. State actual headset refresh/renderer.
2. **Geographic reference (Fedora/ThinkBook workshop)**: pick one small verified Ufa overlook first. Use suitable licensed survey/open map/authoritative photos; record source/attribution, date, CRS and what is fictional. QGIS/OSM as optional verifiable geometry reference, not a forced global rebuild. Explicitly label concept districts as stylized until verified. Separate Pasig/Bulacan.
3. **Blender authoring**: modular terrain, stone terrace, rail, rail carriage prop, windows, station sign, bench and vegetation. Start with silhouettes in neutral light. One native source BLEND per asset/category (or modular library); export glTF 2.0 GLB, metres, named objects, clean normals, UVs, material IDs, pivot/origin, AABB, simple collision, LOD tags. Bake large distant surfaces; avoid heavy texture/alpha overlap. Export each asset once with a manifest and content hashes. Do not assume AI concept image is a usable 3D mesh.
4. **Godot primary native runtime + browser continuity**: use the same engine-neutral GLB and stable scene/object IDs in existing Godot and WebXR adapters. Keep movement, controller inputs, source vocabulary, audio timing and memory progress outside mesh files. Test import scale/orientation and animation; browser factory remains stable. Unity comparison imports same assets in a separately versioned pilot; Unreal optional cinematic/reference render on adequate hardware, no shared live runtime assumption.
5. **Graphics labs**: stage one difference per trial (baked vs simple live sunset; near pine geometry vs billboard; river shimmer toggle; rig 22 vs 26 helpers). Avoid rigid cube-like people: refine proportions, deformation, cloth silhouette and natural gestures. Preserve existing 22-joint standard, optional helpers, idles/walk/cup/blink/talk. PS4 and Quest Touch independent. Give shader/LOD quality presets Low/Balanced/High; default to safe low until test. Avoid copying protected artwork or real-person likeness.
6. **Integrate and release gates**: compare baseline against a single feature change, archive evidence and rollback. Pin asset manifests and no private voices, personal logs or keys in Git. Actual desktop proof then real Quest test, expert/native-language review, fresh CI and explicit approval. Do not promise v1.0 before practical gates.

## Performance test contract (proposed, not measured targets)
- 60-second fixed route twice, same camera, viewport, quality, controller, cast/OBS state and scene content. Separate actual headset capture from desktop/headless readings.
- Report median/p95 frame time, stable FPS/dropped frames, triangles/draw calls and graphics memory where observable. At 72 Hz one frame budget is 13.89 ms; use measured refresh (e.g. 72 Hz) rather than assuming headset runs at it. Desktop baseline budget 16.67 ms at 60 FPS is aspirational.
- For a first profile, cap new textures at 1K for common props and 2K for hero objects subject to actual memory; prefer instanced repeated meshes and baked textures/materials when they preserve readability. Do not impose arbitrary fixed triangle budgets before measuring baseline.
- Check text legibility, rail/walkway scale, start/exit, vertical comfort, no clipping, shader shimmer, repeated recall interaction, no unexpected network requests, no frame-time regression >10% p95 on matched trial without explicitly accepting the trade-off. A passing screenshot is not a passing frame-time or comfort test.
- Native release validation on a real Quest 2 with headset pose, Touch left/right, recenter, captions, pause/resume, audio routing, safe stationary exit; separate desktop PS4 test. If any motion is uncomfortable stop and revert. No private voice recordings or online voice generation.

## Asset manifest example (proposal, not existing file)
```json
{
  "asset_id": "gg:ufa:overlook:rail-v1",
  "source_type": "original_blender",
  "source_reference": "G-G verified source ledger",
  "model": "overlook-rail-v1.glb",
  "sha256": "generated at export",
  "units": "metres",
  "collision": "simple",
  "lods": ["high", "low"],
  "anchor_ids": ["ufa_salawat:lookout"],
  "license_status": "review before distribution",
  "tested": {"blender": false, "godot": false, "webxr": false, "quest2": false}
}
```
The anchor's meaning and approved audio remain separate data. Do not substitute a new word from #206 for an existing Rider word simply because the room ID matches. Preserve stable IDs and existing review status.

## Next workshop deliverables
- G-G visual comparison board (baseline vs one edited prop), 2 actual capture frames per trial + performance receipt.
- Two independent test scenes: Night Train carriage/lantern materials; GG-001 Ufa rail/water/guide. Both standalone first; no large global rewrite.
- Standardized GLB asset manifest, open-source attribution and provenance, engine-specific adapter checklist; R CSV schema for measured frame timing and memory. Personal learning data kept private.
- One clean PR per tested improvement after approval. Keep #205's feature release separate from subsequent graphics work.

## Human curator checklist
- [ ] Desk: confirm actual Night Train progression and Rider rooms, then physical Quest.
- [ ] Approve visual direction and one hero prop.
- [ ] Confirm reference licensing and geography / cultural review.
- [ ] Compare geometry, texture, light and animation on matched scene.
- [ ] Test desktop, PS4, actual Quest Touch, offline and audio controls.
- [ ] Review once, commit reviewed clean assets/docs only; don't auto-merge.
