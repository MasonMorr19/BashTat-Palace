# Memory Palace V58 | Expanding World

Public-safe development checkpoint. This is a separate snapshot, not a replacement for the original private build or main.

## Run locally

From this directory run `python -m http.server 8673 --bind 127.0.0.1`, then visit http://localhost:8673/. For Quest USB: `adb reverse tcp:8673 tcp:8673` then open the same address on Quest Browser. Use the in-app Prepare offline copy button and reconnect once before travelling offline. No API keys or sign-in required. The private laptop-only lookup/bridge API is not included.

## Features

- 21 original memory stops, mapped streets and connected sidewalks, bus/cafe blocks and three cultural grand halls with wardrobes, stained glass and cultural exhibits.
- Three guided bus tours with English captions; select boarding, pause, next stop and safe exit.
- Eight mapped atlas districts, 16 Perches: Ufa, Kazan, Pasig, Bulacan and Istanbul. Turkey is an atlas destination, not yet a full legacy city.
- Directional day/night cycle, moving projected shadows, street lamps and four seasons.
- Five-language living dialogue with three shuffled alternatives per intent (120 draft script lines). Review with native speakers before recording. Recording kit included. No protected game dialogue reproduced.

## Media and privacy

The words at the 21 memory stops speak: `public-speech/` holds copies of computer-made recordings that were already public in this repository's `palaces/` (Bashkort and Tatar, facebook/mms-tts) and in [Diwa ng Tahanan](https://github.com/MasonMorr19/Diwa-ng-Tahanan) (Tagalog, Microsoft Blessica). `tools/build_vr_public_speech.py` makes them, and any private local recording takes priority. Everything else is still left out: the public build omits all private regional pronunciation recordings, synthetic tour voice files, personalized dialogue audio, private source indexes, machine paths, user data, screenshots, credentials and recordings. Existing original instrumental/ambient scores and attributed visual assets are included. Public word lookup and audio-dependent exercises remain limited until authorized recordings and matching index are installed locally. Tour captions work without narration. For a private local build, restore the authorized `speech/` files and `pronunciation-data.js`, place the authorized tour MP3 files in `sound/tour/`, set `TOUR_GUIDE_AUDIO_BUNDLED=true`, add only those files to the service-worker URL list and bump the cache version. Do not commit them. Dialogue recordings can be imported locally using the supplied recording manifest.

## Attribution and limitations

Map database portions and derived geographic data: (c) OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) and [copyright](https://www.openstreetmap.org/copyright). See `MAP SOURCES V58.md`, `district-atlas-data.js` and the build report for source bounds and derivation. Derived geometry is available in this repository under ODbL as applicable. Older Tahanan streets are imaginary; real map districts use stylized footprints, approximate heights, inferred sidewalk widths and simulated traffic. Not survey-quality or real transit directions.

NASA Blue Marble historical imagery: see `geo-sources.json`. CC0 Poly Haven assets: see `physical/asset-register.json` and `sky/credits.json`. Regional reference images preserve individual CC BY 4.0 / CC BY-SA 4.0 / CC0 1.0 license terms and modification notices in `regional-asset-register.json`. Generated MapSynth materials: upstream https://github.com/xirtus/mapsynth, MPL-2.0 notice and manifests retained. A-Frame license retained. Other original code/assets follow the repository's applicable terms; no license change is implied. YouTube references are links only, not copies of protected music.

## Checkpoint cadence

Publish a tested public-safe development checkpoint every three versions, starting V58, then V61, V64, V67, etc. Keep main and each local experimental build unchanged. Use a separate branch/draft pull request, verify the staged file list and public desktop/offline behavior, and report the PR URL and any missing hardware/recording tests before merging. No automatic merges or public private-media uploads.
