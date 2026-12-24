# Offline MIDI Studio and AI runtimes

A companion to [Working offline, the painter, and Hugging Face tools](offline-and-huggingface.md). This note describes a small experimental offline workflow for music practice and image-making tools. The separate local applications, personal recordings, model weights, and project data are not part of this repository.

## MIDI: play a real instrument from the computer

The MIDI Studio is a lightweight local HTML/JavaScript controller. A browser's Web MIDI API turns **a note the player chooses** into a MIDI note-on or note-off message. The USB MIDI interface delivers the message to the instrument. The instrument, not the browser, produces the sound.

```text
Keyboard / on-screen keys / authorized local MIDI file
                 |
       Browser Web MIDI API
                 |
       USB MIDI interface (mio)
                 |
           MIDI OUT -> MIDI IN
                 |
            Korg Volca Bass
                 |
      Headphones / speakers / line-level audio interface
```

MIDI carries note, timing, channel and velocity information; it does not carry audio. The Volca Bass plays its own current synth sound. It is not a flute or accordion sample player. To record the actual instrument, connect its audio output to a suitable line-input audio interface and record a separate audio track in a DAW such as Ardour or a licensed Ableton Live installation. Start with the output volume low.

### Windows and Debian

Use a recent Chromium-based browser with Web MIDI support and Python 3. The separate local studio bundle contains its own HTML, CSS, JavaScript, and launchers. It has no CDN, cloud account, or bundled music.

- **Windows:** extract the local MIDI Studio bundle and double-click `Start-Studio-Windows.bat`. Open `http://127.0.0.1:8603/` if it does not open automatically.
- **Debian:** extract the same bundle. Install prerequisites when online if they are missing, then use the provided launcher:

```sh
sudo apt update
sudo apt install python3 chromium
cd /path/to/extracted-midi-studio
sh start-studio-linux.sh
```

Open `http://127.0.0.1:8603/` in Chromium. The launcher binds to loopback only; it does not share the studio over the network. Stop the server with Ctrl+C in its terminal.

1. Connect the USB mio. Connect the interface's MIDI OUT to the Volca MIDI IN.
2. Choose **Enable MIDI access**, and grant the browser's MIDI permission.
3. Select the mio output and the MIDI channel configured on the Volca (often channel 1).
4. Play the on-screen keys or press the mapped computer keys. Adjust octave and velocity manually.
5. Use **Stop / All notes off** or Escape to release outstanding notes. Stop before changing devices.

### Import an existing melody

Import only a local MIDI file that the player owns or is authorized to use. The player chooses a track and source channel explicitly, then presses Play. Existing note timing and velocity are preserved and remapped to the selected instrument channel; system-exclusive messages, program changes, and effects are not forwarded. Format 0/1 standard MIDI files with PPQN timing are supported by the prototype. No music is generated automatically or fetched from the internet.

A MIDI file is different from MP3, WAV, or a video. Recording or transcription requires an authorized source; YouTube links alone are not music files. Recording a personal performance is a separate audio-interface task.

### Validation

Windows recognized both mio endpoints and a physical controller test succeeded. An isolated browser test verified the permission gates, control layout, and safe local-file import without accessing hardware or sending notes. The Debian launcher is included; device permissions and physical MIDI playback on Debian still need to be tested. Browser MIDI support can vary by browser and operating system.

## Portable offline AI toolkit

The runtime is the program that loads a model. The model weights are separate data files. Keep the archives, model files and assets outside Git; verify their checksums and licenses before use. No API keys or cloud accounts are required for local inference once compatible runtime, weights and dependencies are available.

| Runtime | What it does | Verified archive selection |
|---|---|---|
| [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13683) | GGUF text-model inference, local chat and coding assistance | CPU x64 Windows and Ubuntu/Linux build, release b13683 |
| [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1300-43c763e) | GGUF image model inference and offline artwork generation | CPU x64 Windows and Ubuntu/Linux build, revision 43c763e |

The four archives were downloaded and SHA-256-checked against their official GitHub release metadata. This verifies the downloads, not runtime performance or Debian compatibility. The Ubuntu binary may require compatible system libraries on Debian; use the official build instructions if needed. Start with a small test, rather than assuming every quantized architecture will load.

### Qwen image-model companions

For an existing compatible Qwen Image 2.1 diffusion GGUF, the [stable-diffusion.cpp Qwen Image 2.1 instructions](https://github.com/leejet/stable-diffusion.cpp/blob/master/docs/models/qwen_image_2.1.md) describe the additional components:

- [Qwen Image 2.1 VAE](https://huggingface.co/Comfy-Org/Qwen-Image-2.1/tree/main/vae): `qwen_image_2.1_vae_bf16.safetensors` (about 676 MB).
- [Qwen3-VL-8B-Instruct GGUF](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF/tree/main): `Qwen3VL-8B-Instruct-Q4_K_M.gguf` (about 5.03 GB).
- The existing diffusion GGUF; choose the smaller compatible quantization for initial testing.

A model's filename is not proof of its identity, licensing, or compatibility. If a multi-part GGUF is missing a shard, obtain the matching original revision rather than attempting to run an incomplete model. Check the Qwen research license and other applicable permissions before distributing generated assets.

For modest integrated graphics, CPU inference can be slow. Test a small image, monitor memory and temperatures, and do not leave sustained heavy generation unattended until the machine is known stable. Higher quality images can later become static, optimized textures in an offline 3D application. Avoid real-time generation in the headset itself.

## Design principle

Keep the language-learning repository independent from local MIDI files, model weights, private artworks and credentials. A browser-based tool can be portable and useful without requiring an internet connection during ordinary use. Public documentation explains how the pieces fit together; the personal projects and content stay on the user's own machine.
