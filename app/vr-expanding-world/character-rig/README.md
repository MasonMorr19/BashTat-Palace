# Character Studio V78: public asset checkpoint

This is a narrow, additive source and original-model release, not a replacement for the public world. The existing palace, village, dialogue, voice files, and controls are unchanged. The public service worker adds only the six studio resources and a new cache version.

With the public VR web server running, open /character-studio/. Select either fictional character, inspect the shared 22-joint skeleton, play or scrub seven motions, orbit the camera, and attach the existing tea cup to the right hand. No audio is required or included.

## Canonical rig

Both original GLB models are stored in physical/characters/motion77 and have the stable 22-joint hierarchy, skin weights, Blink/Smile/JawOpen morphs, and seven clips (idle, walk, jog, talk, cup_hold, greet77, look77). Keep the verified model hashes and joint names unchanged. New variants must be tested separately; preserve character IDs, costumes and voice associations in world integration. Dot owns geometry, rigging, animation and world QA; Claude supplies audio-only manifests.

## Check locally

From app/vr-expanding-world, with Node.js 22+:

    node character-rig/verify-character-rigs.cjs
    node character-rig/verify-character-rigs.cjs --candidate path/to/variant.glb
    node character-rig/qa-studio.cjs
    node character-rig/qa-studio.cjs --offline

The browser test starts its own loopback server and isolated Chromium profile. Set CHROME_PATH to a Chrome/Chromium executable if needed; STUDIO_PORT and STUDIO_CDP_PORT can override the default ports.

Verified in a clean checkout of public main: 99 canonical binary checks and 43 Chromium interaction/render/offline checks, including both original models, seven clips, visible skeleton, pause/scrub, orbit and actual hand attachment. The actual Prepare offline copy button reported 1,304 saved assets; the fresh cache stored 1,305 entries including its ready marker. All 11 public speech regression tests passed; both characters and the cup attachment reopened with network disabled. The original public world reopened offline with 119 catalogued rooms. No uncaught browser errors or missing required HTTP assets.

The public world itself has not been upgraded to the private V78 world, and physical headset/controller testing remains pending. No personal voice, vault data, private queues or other restricted recordings are included.