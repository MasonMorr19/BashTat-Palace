# BLUE ATLAS TV · Animation and Mind Mesh studio

**Proposal · G-G graphics workshop · 1 January 2027**  
This is an original project design for reviewed, local cartoons and short films. It is not a deployed television service, a paid AI purchase, or a replacement for the current VR app.

## The idea: one workshop, two outputs
The Memory Palace is a world to explore; BLUE ATLAS TV is a world to watch. The same original character, props, stable locus IDs, cultural references and approved language scripts can be reused for both. The interactive build retains a low-cost model and control/recall logic. The animation build retains a higher-detail model, directed camera movement, expressive bones, lighting and editing. A rendered episode can play smoothly on simpler hardware because the hard rendering work is already done.

### Optional auto-rigging lane
The supplied reference exhibits Hyper3D/Rodin auto-rigging with editable skeleton, skinning and GLB/FBX exports. The provider's [animation asset](https://hyper3d.ai/use-cases/animation) and [rigging API documentation](https://docs.hyper3d.ai/en/api-specification/rigging) describe rigging-ready meshes, skinning methods, formats and bone templates. Treat advertising claims as hypotheses; actual topology, bone count, weights, finger/face deformation, plan/license and cost require inspection. Do not upload private face/voice material, third-party character art, or personal project files. No credits or accounts are authorized here.

**Start free/local:** use our original 22-joint Character Studio rig and existing animations. Add optional compatible 26-joint helper bones where useful; cinematic finger joints/blendshapes may be additional, never required by the lightweight runtime. Try one original guide asset in an external auto-rig only after approval and quote. Import to Blender, retarget canonical joint names/rest pose, inspect hand/shoulder/wrist/elbow/knee/foot deformation and cloth clipping before approving. [Godot stable 3D asset import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) supports glTF; verify each actual importer.

## Roles in the Mesh
| Mind | Role |
|---|---|
| ThinkPad (main driver) | Storyboard, editor, local playback and OBS preview; curate accepted clips, record authentic audio only when separately authorized. |
| ThinkBook (container / rendering workshop) | Blender scene assembly, offline image-sequence rendering, version-locked worker jobs; queue validation and packaging. Use Linux for manual edits where desired; compatible Windows jobs remain possible. |
| HP Stream / Lubuntu (lightweight node) | Catalogue, storyboard notes, low-resolution previews, review; no heavy 3D render or giant model downloads. Later, an opt-in open-knowledge seed for specifically approved outputs only. |
| Sabrent | Versioned assets and rendered-master archive; copy, checksum, verify. Large (>25 GB) offloads prefer verified mind-to-mind bridge rather than ordinary removable USB. OS remains authority. |

All roles are planned, not a tested rendering farm. Use current hardware baselines before distributing jobs. A LAN, not an Internet-exposed service, is the first deployment. Local devices only see deliberately selected assets.

## How we produce a short film
1. **Script / storyboard**: use Obsidian source-linked cards, an approved language line and stable anchor IDs (Hearth & Thread). Separate written facts, imaginative story, culturally reviewed wording, timing and shot IDs. Create accessible captions.
2. **Model and rig**: original .blend and GLB; keep reusable rig/animation, materials and textures. Grade silhouette and movement before detail. Source provenance and rights in manifest. High-detail cinematic model and web/VR LOD are distinct exports, not mutually exclusive.
3. **Layout and animate**: Blender timeline, cameras, staged lighting, poses, walk cycles, acting, facial expressions; use the real-scale scene. Godot or Unity can preview interactive versions; Unreal is optional for high fidelity offline experiments, not required or an automatic replacement.
4. **Render**: begin with a 10–20 s silent original shot at 720p or 1080p/30; render PNG frames, resume missing frames only. On a weak machine use a low-sample/baked-light preview. Blender Eevee for the first quick animation or Cycles for a later quality comparison. Keep renderer/version, scene hash, frame range, seed and color-management settings consistent.
5. **Assemble**: local FFmpeg combines the completed frame sequence into H.264 MP4, adds approved captions as WebVTT/SRT and only authorized audio. Keep original images/audio/captions separately. Do not generate or reconstruct protected music; use original authorized material or silence. OBS is for capturing a preview or private VR demonstration, not the render engine.
6. **Review and TV publish**: test video decode and A/V sync, captions, rights, source attribution, exact aspect ratio. Approve an episode before adding to the catalogue. An editor-only draft stays private. Nothing is automatically streamed or posted to Twitch/Discord/GitHub.

### First storyboard (proposed, no rendering or credits yet)
**Episode BA-TV-001: The train and the overlook (12 seconds, caption-only test)**
| Shot | Time | Picture | Learn / words |
|---|---:|---|---|
| S01 | 0–3 s | Original nighttime carriage, blue exterior / warm interior; train window slowly moves | Establish the fictional Night Train, no factual rail route implied |
| S02 | 3–6 s | An original guide gestures to a lit word lantern | Display an existing reviewed prompt; the proposed Russian text is held until native review |
| S03 | 6–9 s | Cut to Ufa stylized overlook and rider silhouette | Introduce the recognizable hearth / anchor |
| S04 | 9–12 s | Still view and a simple recall question before a fade | Invite the viewer to recall away from the screen |

Render as a silent mood/animation sample first; later approved audio can be mixed independently. Use existing original assets, not screenshots from the Hyper3D ad. The draft #205 VR story is not re-authored by this storyboard.

## TV Workshop design
A local responsive web app with three clear lanes:
- **Watch**: our own reviewed MP4 files and SRT/WebVTT captions (H.264/AAC where lawful audio exists), episode descriptions and rights notes. Works in phone/laptop and Quest browser as a conventional 2D player; a future optional VR cinema screen loads approved media. No need to install Blender on phones.
- **Create**: select a template, enter shot description, choose a reviewed character/scene, add a source note and submit a *draft* storyboard. Export JSON/Markdown for editors. Guests can draft locally if permitted; no arbitrary commands, API keys, unrestricted uploads or direct execution.
- **Render & review**: an authenticated editor accepts a job, chooses preset/range, worker validates a manifest, renders locally, compares hashes and publishes only after human review. Existing World Live TV remains the distinct viewer for external streams: our locally produced content can be added as an own-channel category, not re-broadcast external TV.

Use a small HTTP/HTTPS LAN application with explicit trusted network/interface, password or appropriate access controls for editor actions, read-only viewer role, token/CSRF protections, size limits and no public ports. Browser mobile and VR playback can be validated with local media/secure context; true immersive WebXR separately needs trusted HTTPS or supported localhost. Store only approved episode assets under a single media root and reject traversal/private files. Start PC-only loopback; enable LAN after confirming device/network, access scope and privacy. Do not disable firewalls globally.

### Package and job contract (proposed)
```json
{
  "job_id": "BA-TV-001",
  "scene_id": "gg:night-train:carriage-v1",
  "asset_manifest_sha256": "computed upon approval",
  "blender_version": "pinned by the first worker",
  "fps": 30,
  "frames": {"start": 1, "end": 360},
  "preset": "preview-720p",
  "output": "image-sequence",
  "review_status": "draft",
  "audio_status": "silent"
}
```
A worker never interprets submitted text as a shell command. For distributed rendering, preflight matching Blender versions, scene dependencies, font/color settings and hashes; render disjoint ranges (1–120/121–240/241–360), check for gaps and verify each output range before FFmpeg assembly. Compared to USB, Mind Mesh Ethernet is valuable for a verified archive or frame batch; never assume raw link speed equals durable write throughput. Avoid transferring multi-GB frame sequences to HP Stream.

## Five learning objectives
1. Explain why a mesh, skeleton, animation and rendered film are different.
2. Build an original rigged character, safely retarget and compare deformations.
3. Turn a locus into storyboard, shot list and caption; retain source provenance.
4. Render a frame sequence reproducibly; verify an intentionally small cross-device job.
5. Serve approved media on a private LAN with a device-friendly viewer and protect personal recordings, logs and data.

## Definition of the first milestone
- One existing character, one 12-second silent scene; 360 complete frames at 30 fps, exact manifest and reproducible assembly.
- Same asset shown in browser/Godot lightweight preview (separately tested), not an assumption of identical output.
- Test video decoding/captions on laptop, phone and Quest as ordinary playback. Record actual device results, not simulated success.
- Build a local-only prototype first. Once approved, demonstrate LAN viewer/creator without sharing private media or credentials.
- No paid model upload, actual voice generation, publishing or connection changes in this PR.
