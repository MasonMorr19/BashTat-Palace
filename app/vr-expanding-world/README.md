# Memory Palace VR | Public edition, 31 December 2026

**Which version is this?** The V64 Natural World with everything added to it since: Palace rooms, A Village Evening, character voices, spoken dialogue and the V78 Character Studio (its own page, `character-studio/`). Versions after V78 are private builds on the owner's computer. When you publish a checkpoint, change the date and versions here, in the page title and in the small line above the heading.

Public-safe development checkpoint. This is a separate snapshot, not a replacement for the original private build or main.

## Run locally

From this directory run `python -m http.server 8673 --bind 127.0.0.1`, then visit http://localhost:8673/. For Quest USB: `adb reverse tcp:8673 tcp:8673` then open the same address on Quest Browser. Use the in-app Prepare offline copy button and reconnect once before travelling offline. No API keys or sign-in required. The private laptop-only lookup/bridge API is not included.

## Features

- 21 original memory stops, mapped streets and connected sidewalks, bus/cafe blocks and three cultural grand halls with wardrobes, stained glass and cultural exhibits.
- **Palace rooms**, from the first VR version: 12 places (11 Bashkort places and Kazan) with seven rooms each, 168 words to hear, recall and reveal, and the palace pictures on the wall. Four scenic walks without words: Ufa, Kazan, the Bosphorus and the Pasig lantern garden. Wind, water and bird sounds, and an optional 20-minute pace timer. Open **Streets & learning**, then **Palace rooms**; in VR, use the menu page of the same name.
- **A Village Evening**, a seventeenth place in Palace rooms: one short story of our own in seven rooms, from the river at dusk to the first star. Its 33 Bashkort words come in four layers (8, 14, 30, then all 33); the **Layer** button adds the next ones, and the last word is *peace*. The pictures were painted for it on a home computer with SD-Turbo. Four words are spoken by a real person (credits below); the others use the same computer voice as the other rooms. All still need a native speaker's check. Common Voice recordings are not used: they may not be shared again.
- **Story walks:** The Two Brothers and the Sky, The Ferryman, The Beekeeper's Winter and The Two Listeners. Open **Palace rooms** and choose **Start the story**, or select the **Story walk** panel in A Village Evening or the Blue Dome Courtyard. Lines are spoken with captions in English; in the three scenes a quieter English voice follows. You choose when to move to the next room. The rooms stand in for the scenes: there is no boat or railway carriage yet.
- Three guided bus tours with a spoken English guide and captions; select boarding, pause, next stop and safe exit.
- Eight mapped atlas districts, 16 Perches: Ufa, Kazan, Pasig, Bulacan and Istanbul. Turkey is an atlas destination, not yet a full legacy city.
- Directional day/night cycle, moving projected shadows, street lamps and four seasons.
- Five-language living dialogue with three shuffled alternatives per intent (120 draft script lines). Review with native speakers before recording. Recording kit included. No protected game dialogue reproduced.

- Native Gamepad controller profile, analog desktop movement, optional Quest grip inspection, spatial object study and in-world action menu.
- Twelve original Blender physical objects for market, cafe, school and arena stations; text-first vocabulary labels.
- Three original tileable PBR material families (brick, aged concrete, wood), distance-based decoration batches, contact shadows and wet-pavement material variation.
- Peace Commons: fictional dialogue captions and two peaceful outcomes narrated by Mason.

**Lighter to draw.** `static-merge.js` joins the parts of a model that never move. When you add a room or street scene, call `StaticMerge.bake(group, {keep: [moving parts], built})` after building it, and list everything that moves, hides or changes in `keep`.

## Media and privacy

Every word the world shows can speak: the 21 memory stops, the eight mapped districts, the palace rooms and the word bank, and most of the twelve study objects (13 object words have captions only). `public-speech/` holds copies of 718 computer-made recordings that were already public in this repository's `palaces/` (Bashkort, Tatar, Turkish and Russian, facebook/mms-tts, CC BY-NC 4.0) and in [Diwa ng Tahanan](https://github.com/MasonMorr19/Diwa-ng-Tahanan) (Tagalog, Microsoft Blessica). `tools/build_vr_public_speech.py` makes them and copies the room pictures from `palaces/`; any private local recording takes priority. Still left out: private pronunciation recordings, synthetic tour voice files, dialogue recordings, private source indexes, machine paths, user data, screenshots and credentials. Existing original instrumental/ambient scores and attributed visual assets are included. Looking up a word outside these lists still needs local recordings and their index. Tour captions work without narration. For a private local build, restore the authorized `speech/` files and `pronunciation-data.js`, place the authorized tour MP3 files in `sound/tour/`, set `TOUR_GUIDE_AUDIO_BUNDLED=true`, add only those files to the service-worker URL list and bump the cache version. Do not commit them. Dialogue recordings can be imported locally using the supplied recording manifest. Peace Commons shows captions for lines without a recording. Dialogue files a visitor imports stay in the browser session. No microphone, listening lab or source-index server is included.

**Real speakers.** Four Bashkort words are spoken by a real person, not a computer: recordings by **Borovi4ok** from Wikimedia Commons, trimmed, evened in volume and saved as MP3.

| Word | Recording | License |
|---|---|---|
| ағас (tree, wood) | [Ba-ағас.ogg](https://commons.wikimedia.org/wiki/File:Ba-ағас.ogg) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0) |
| бал (honey) | [Ba-бал.oga](https://commons.wikimedia.org/wiki/File:Ba-бал.oga) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0) |
| бысаҡ (knife) | [Ba-бысаҡ.ogg](https://commons.wikimedia.org/wiki/File:Ba-бысаҡ.ogg) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0), our copy too |
| икмәк (bread) | [Ba-икмәк.ogg](https://commons.wikimedia.org/wiki/File:Ba-икмәк.ogg) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0), our copy too |

The palace rooms show the credit beside the words. To add another, list it in `real-speech-sources.json`, run `tools/build_vr_real_speech.py` and add its row here. Only recordings whose license allows sharing belong here.

**Who speaks how.** Women say their words with a woman's voice and men with a man's. The ordinary clips are a man in Bashkort and Tatar and a woman in Tagalog, so `cast-speech.js` adds 48 clips where a character needs the other one: Bashkort and Tatar women get a tone from OpenVoice v2 (MIT), and Tagalog men are recorded with facebook/mms-tts-tgl (CC BY-NC 4.0). The cast is in `recordings/voices.json`; `tools/build_vr_cast_voices.py` makes the clips.

**Dialogue speaks too.** All 120 lines of the dialogue panel have recordings from `recordings/`, and a resident says a line in their own voice (`dialogue-audio.js`, made by `tools/build_vr_dialogue.py`). In Peace Commons every line of the two visitors speaks, each with a voice of their own. All wording is a draft that no native speaker has checked. The voices are computer voices for non-commercial use (CC BY-NC 4.0).

**Story walks and bus guide.** `tools/build_vr_story_walks.py` copies them from `recordings/story-walks` and `recordings/studio-voices` after checking each file. English voices were made with ElevenLabs, and Bashkort and Tatar with MMS (CC BY-NC 4.0), some with OpenVoice v2 tones (MIT). Treat all of it as non-commercial. The Bashkort and Tatar lines still need a native speaker's check. The draft local-language bus announcements are not used.

## Attribution and limitations

Map database portions and derived geographic data: (c) OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) and [copyright](https://www.openstreetmap.org/copyright). See `MAP SOURCES V58.md`, `district-atlas-data.js` and the build report for source bounds and derivation. Derived geometry is available in this repository under ODbL as applicable. Older Tahanan streets are imaginary; real map districts use stylized footprints, approximate heights, inferred sidewalk widths and simulated traffic. Not survey-quality or real transit directions.

NASA Blue Marble historical imagery: see `geo-sources.json`. CC0 Poly Haven assets: see `physical/asset-register.json` and `sky/credits.json`. Regional reference images preserve individual CC BY 4.0 / CC BY-SA 4.0 / CC0 1.0 license terms and modification notices in `regional-asset-register.json`. Generated MapSynth materials: upstream https://github.com/xirtus/mapsynth, MPL-2.0 notice and manifests retained. A-Frame license retained. Other original code/assets follow the repository's applicable terms; no license change is implied. YouTube references are links only, not copies of protected music.

## Checkpoint cadence

Publish a tested public-safe development checkpoint every three versions, starting V58, then V61, V64, V67, etc. Keep main and each local experimental build unchanged. Use a separate branch/draft pull request, verify the staged file list and public desktop/offline behavior, and report the PR URL and any missing hardware/recording tests before merging. No automatic merges or public private-media uploads.

See V64 ASSET SOURCES.md for original additions and QA.md for validation limits. The private/local test does not imply that the separate public edition has passed real desktop, offline, or hardware playtests.

## Public narrator

Mason welcomes you once per visit, introduces places and guides both endings in Peace Commons.
Select a word, change rooms or leave to stop narration. **Alt+N** saves your preference on this device.
A caption with “not recorded yet” is silent. The first release contains captions only.
It has 92 lines in English, Russian, Tatar, Bashkort, Tagalog and Turkish; greetings follow the place.

The computer-made voice is **Mason - Public (generic)** (ElevenLabs voice ID `dbNx5GVSCCHMpkEnLXs2`), a designed
plain American voice with no accent tags. It speaks all six languages. Only its clips belong here: never a recording
or clone of a real person. Treat all ElevenLabs audio as **non-commercial** pending rights confirmation.
Keep language review flags until a native speaker checks the lines.

Keep IDs stable in `narrator/lines.json`. The displayed words come from `text`.
Use the exact `prompt` for Eleven v4 and the exact `file` under `narrator/clips/`.
Mark a line ready only after its MP3 exists, and add its `voice_id` and `sha256`. The check fails on any other voice,
a changed file, two identical clips, or a file from the owner's private narrator kit. Run `python tools/check.py` from the repository root.
Bump the matching cache names in `sw.js` and `offline-cache.js` when changing the manifest or clips,
then prepare offline access again. Use a separate origin for each installation to keep caches independent.
