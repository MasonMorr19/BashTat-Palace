# BashTat Palace — Civic Venues V32

Self-contained offline-first browser/WebXR experiment. This folder does not replace the existing Palace app or Godot native lab.

## Quick start

From the repository root, run:

    python3 -m http.server 8646 --bind 127.0.0.1

On Windows, use `python` instead of `python3` if appropriate. Open http://localhost:8646/app/vr-civic-venues/. For an authorized USB-connected Quest headset:

    adb reverse tcp:8646 tcp:8646

Open the same address in Quest Browser, select **Enter VR**. For desktop, use WASD or arrow keys, mouse look, and the HUD; direct standard gamepad support is optional. Select **Prepare offline copy**, keep the local server running until preparation completes, and refresh. Browser support for WebXR and local caching varies.

## What's new from V26

- V27–28: nine original furnished rooms, weather, local spatial effects, optional haptic cues, selected local video, and adjustable standing eye height.
- V29–29.1: local audio-file queue, public listening references (external links only), and a tested stereo depth correction. Classic and detailed grass/facades are mutually exclusive.
- V30: 21 illustrated neighborhood exhibits and 22 rest islands.
- V31: 42 fictional adult residents (14 role types per region) with source-catalog vocabulary practice. Text-only dialogue.
- V32: nine enterable arenas, galleries and language schools, 27 additional learning stations, interior collisions and return portals. Three regions (Ufa, Kazan, imagined Tahanan). Each still has seven connected memory stops.

The interior doorway uses an explicit transition within the same WebXR scene; it is not a faithful spatial reconstruction of a real building. Tahanan is an authored study walk, not a surveyed Philippine itinerary. All models, people and cultural exhibits are original educational illustrations.

## Developer / Claude handoff

- `walk-data.js`: map-derived route/building outlines with source vocabulary; see DATA-SOURCES.md.
- `street-walk.js`: scene lifecycle, motion, collision, input and standing eye calibration.
- `street-detail.js`: rich/balanced/classic, original texture packs and exclusive fallback geometry. Keep camera near = 0.15 and far = 1800 unless re-testing stereo.
- `living-scenes.js`, `culture.js`, `interior-world.js`, `sensory-trail.js`: culture guide, activities, furnished rooms, audio, optional local video and weather.
- `neighborhood.js`, `residents.js`, `venues.js`: new batch-instanced street exhibits, occupations and dialogue, indoor portals and learning stations. Indoor collision intentionally overrides external route bounds.
- `xr-input.js`: Touch and hand ray input. Browser standard gamepad support remains, but no proprietary PC controller bridge or server is included.
- `sw.js`, `offline-cache.js`: scoped offline cache, version and asset list. Update the cache when changing the app.
- `materials/generate-original-materials.py`: reproducible synthetic textures and illustrations using Pillow. No personal photos or satellite imagery.
- `sound/generate-city-ambience.py`: original non-musical ambience source, optional conversion via FFmpeg.

The public edition is static and uses only local browser storage; it contains no recordings, personal files, prompts, credentials, device serials, model weights, private paths, private audio, local API services or recording tools. Choose authorized audio/video files yourself. External YouTube catalog links are references only and must be opened explicitly. No embedded streams, scraped audio, uploads, or analytics.

Keep additions isolated here. Browser regression tests in the local development edition covered all 21 street landings, 42 resident conversations, nine building entries/exits and 27 indoor stations. Physical headset testing is still necessary for this exact public edition. See DATA-SOURCES.md for attribution.
