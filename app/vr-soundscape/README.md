# BashTat Palace VR – Soundscape preview

An experimental, local WebXR edition of the language-learning palace, derived from the V14 soundscape prototype. No account, microphone, private recording, casting bridge, or personal files. The source artwork is already in the BashTat-Palace repository. The public preview uses simplified geometry and excludes personal studio and AI depth assets.

## Run
From the **repository root** run `python -m http.server 8622 --bind 127.0.0.1` (Windows) or `python3 -m http.server 8622 --bind 127.0.0.1` (Linux). Open `http://127.0.0.1:8622/app/vr-soundscape/`. For Quest 2 with developer mode, USB debugging and adb authorized: `adb reverse tcp:8622 tcp:8622`, then browse to `http://localhost:8622/app/vr-soundscape/`. Use Prepare offline copy and wait for cache completion before unplugging. The repository artwork paths must be present.

## Controls
Quest Touch/hand tracking and teleport are default. Optional comfort walking: select Slow walk, left stick moves, right stick snap turns. A standard-mapped PlayStation controller is optional; pair with the device running the browser, press a button, enable PlayStation gamepad. Cross selects by gaze; L1/R1 move chambers; Triangle recenters. Actual PS4 hardware pairing may vary; simulated standard gamepad was tested.
Choose Nature, Rain, Wind, Passing city bus or Busy city street, then explicitly enable sound; select Quiet or Mute to stop. These are original synthesized environmental sounds, not real recorded city audio. In-VR front-right Soundscape panel cycles modes; rear-left sound panel toggles playback. Motion pause is available.

A-Frame license included. Sky textures: CC0, see sky/credits.json. Gate meshes: stylized project-generated models. No private content, media capture or audio files are included. Cultural scenes are educational, stylized and not exact architectural reconstructions.
