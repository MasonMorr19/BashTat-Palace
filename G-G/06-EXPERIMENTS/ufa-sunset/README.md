# GG-001 · Ufa at sunset

![A brass ring and ember above the river](sunset.jpg)

Stand at the rail. Name the city and the land around it. Reveal the words, look back toward the river, then close the card and try again. The hovering dial is an invented memory aid. The setting is a stylized study, independent of any surveyed route.

## Start

Open this directory's project.godot in Godot 4.8 and press F5, or run the command below from this directory. The model is included. No plugins, downloads, sign-in, audio or Python are required to play.

    godot --path .

| Input | Action |
|---|---|
| WASD | Walk within the terrace bounds |
| Left drag | Look around |
| E or Space | Show or hide the recall card |
| R | Restore the initial view |
| F | Toggle shimmer on the water |
| H | Hide or show the controls |

On a PC with a configured OpenXR runtime, try the following separately. Use a clear play area and stay stationary. Look at the amber crystal for 1.2 seconds and then away. Repeat to hide the card. End the session if the pose, floor, graphics or scale are uncomfortable.

    godot --path . --xr-mode on

The desktop and XR paths are separate. There is no native Quest APK or new PS4 or Touch mapping. Test a real headset before considering integration. Missing XR runtime support may leave the app in desktop mode. A working desktop window cannot establish stereo success.

## Rebuild and compare

    python3 sculpt.py
    godot --headless --path . --quit-after 3 -- --test
    blender --background --factory-startup --python render.py

The first command rebuilds the GLB and the third replaces the JPEG in this directory. Use a working copy. The Blender image shows the actual geometry without Godot UI, shader effects or VR. The smoke test checks that the mesh loads and the card toggles. It cannot validate GPU output, glyph appearance or performance.

The study uses vertex colors, a single indexed mesh and an unlit material. Surface highlights are geometry with a small runtime shader. The 3D assets are authored here with no external textures or sampled music. The initial Ufa word pair and glosses come from the [existing Arrival record](../../../app/vr-detailed-streets/walk-data.js). They remain subject to the project's language review. No source vault was modified.
