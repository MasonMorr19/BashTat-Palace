# BashTat Palace — Detailed Streets V26
A standalone, offline-first **experimental browser / WebXR preview**. It does not replace the existing Explorer or the native Godot prototype.

## Quick start
From the repository root, run:

    python3 -m http.server 8640 --bind 127.0.0.1

Open http://localhost:8640/app/vr-detailed-streets/. For Quest USB, use your authorized ADB USB connection and run:

    adb reverse tcp:8640 tcp:8640

Then open the same URL in Quest Browser. No serial or credentials included.
Direct use requires a browser with WebGL; actual immersive VR requires WebXR and supported hardware. Choose **Prepare offline copy** and refresh once. Live external audio needs connectivity; the bundled environment is local.

## Features
- Ufa and Kazan mapped pedestrian routes, seven themed loci each; plus a separate **imagined** Tahanan Tagalog study walk with seven loci.
- Four walking speeds, teleportation, Quest Touch pointing, optional directly paired standard gamepad, desktop keyboard/mouse.
- Original illustrative café, gallery, hockey practice, garden, home and language-guide experiences.
- Detailed instanced windows, original procedural brick, stone, and pavement, street furniture, lighting presets, Rich/Balanced/Classic graphics.
- Two vocabulary cues per locus, browser-local learning and experience progress. Region changes preserve the same scene; regions are not one real geographically continuous city.
- **Hear the words:** two Listen panels at every stop, and two buttons on the page, play the project's recordings (computer-made voices). A word can be heard before it is revealed. Ufa and Kazan use the clips in `palaces/`; the 13 Tagalog clips are copied from the Diwa ng Tahanan vault into `sound/words/`. After changing the words in walk-data.js, run `python3 tools/build_vr_street_audio.py` from the repository root; it stops if a word has no recording.
- Words can be revealed from 7 m, which is where teleport lands you, and revealing them counts the stop as visited.
- Original non-musical five-minute city ambience and an optional file picker or user-selected authorized HTTPS audio URL. No audio/video or microphone capture, upload, analytics, PC-controller bridge, personal music or recording is included.
- No internet libraries/CDNs. A-Frame and its license are included. Geometry and facades are artistic approximations. Tahanan is an imagined set of study themes, not a surveyed route.

## Developer / Claude handoff
- walk-data.js: local geographic route/building geometry and educational cue data (see DATA-SOURCES.md). The Tahanan section uses original authored geometry.
- street-walk.js: single A-Frame scene, walk/collision/region switching, memory cues, progress.
- living-scenes.js and culture.js: fictional characters and small activities, independent optional local audio.
- street-detail.js: batched procedural facade layers, street furniture, lighting controls; preserve the Classic fallback.
- ambient-effects.js and sound/: non-musical ambience. sound/generate-city-ambience.py renders a WAV using NumPy/SciPy; optional FFmpeg conversion:

    ffmpeg -i city.wav -c:a libopus -b:a 56k city-5min.ogg

- xr-input.js: tracked-pointer controller selection and hand ray support.
- sw.js and offline-cache.js: scoped offline cache. Increment cache version and include each new local asset.

Keep the original project catalog and builders untouched; treat this isolated folder as a lab. The app's educational stop and experience counts are not the canonical repository counts.
Browser tests cover all 21 safe landings and graphics/detail switching. Physical headset performance remains a separate test. Do not commit browser progress, personal media, recordings, user inputs, model weights, device identifiers, credentials, or local configuration.
