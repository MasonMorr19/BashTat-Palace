# Working offline, and which Hugging Face models help BashTat

Written 2026-12-20 for the PC in `Desktop\bashtat_git` (Ryzen 5 3500U, no graphics card, 22 GB RAM).
"Offline" means: no internet at all, only what is already on the PC.

## 1. The painter (`paint.bat`, Desktop "BashTat paint")

**What it is.** A small page in your browser at `http://127.0.0.1:8766` (only this PC can open it).
It shows one card for every station and every pook room of the three Minds: 163 cards. Each card has
a prompt in English (the place plus three of its words), a picture box and three buttons.

**How a picture is made.** The prompt gets a house style in front of it ("soft watercolour storybook
illustration, warm peaceful light, no text") and a fixed number called the seed. The same prompt and
seed always give the same picture; **🔁 Again** adds 1 to the seed for a new try.

| Button | Engine | Where it runs | Time | Internet | Licence |
|---|---|---|---|---|---|
| 💻 Paint | `stabilityai/sd-turbo` | your processor | ~20-110 s (first one slowest) | **no** | Stability AI community licence, non-commercial |
| ☁️ Paint online | `black-forest-labs/FLUX.1-schnell` | Hugging Face ZeroGPU, with your login | ~20 s | yes (the prompt is sent to that Space) | Apache-2.0 |

FLUX makes better pictures but uses your free daily GPU minutes, and it follows the words you give it:
name the landmarks ("Galata Tower, Golden Horn, fishermen on the bridge, mosque domes"), or it may
paint another city. Edit the prompt on the card before you paint; your edit is kept.

**Where pictures go.** `palaces/<palace>/pictures/<id>.jpg` plus `index.json` (prompt, seed, engine,
time). They stay on the PC (git ignores them) until you decide they should go on GitHub.

**Rules kept in every prompt:** no text in pictures, no weapons or violence, no real people's faces
(Rose only as a red rose), peaceful scenes.

## 2. What works with no internet

| Works offline | Needs internet |
|---|---|
| BashTat app (Streamlit) and the browser page `web/bashtat.html` | Google voice (gTTS) for text that has no recorded clip |
| Every recorded clip (Bashkir, Tatar) | `find_media.bat` (searches radio, podcasts, TV) |
| `record_audio.bat`, `stop_recording.bat`, `fix_letters.bat` (voices already on the PC) | Playing radio, podcasts and TV |
| `paint.bat` with 💻 Paint | ☁️ Paint online |
| `build_turkish.bat`, the Turkish verb engine, Obsidian vaults | Downloads (`open_data`, new models) |
| Live captions (`run_captions.bat`; models already on the PC) | `push_recordings.bat` and `git push` |
| **`git commit`** (saving a version on the PC) | |

## 3. Save (commit) offline, put on GitHub (push) later

Git keeps a full copy of the history on your PC, so committing needs no internet; only `push` does.

1. Open the folder in a terminal: `cd %USERPROFILE%\Desktop\bashtat_git\bashtat_main`
2. See what changed: `git status`
3. Check that nothing is broken: `python tools\check.py` and `python -m pytest -q tests`
4. Save it on a branch (never on main):
   ```
   git checkout -B my-work-2026-12-20
   git add -A
   git commit -m "What I did, in plain words"
   ```
   You can commit as often as you like while offline. Pictures and `open_data` are left out automatically.
5. When you are online again: `git push -u origin my-work-2026-12-20`, then open the link git prints
   and press **Create pull request** (or type "push" in the BashTat thread and Claude does it).
   For clips only, `push_recordings.bat` does all of this for you.

## 4. Hugging Face models: what is already on the PC, and what would help

All of these run on the processor. "On the PC" = already in `%USERPROFILE%\.cache\huggingface\hub`.

| Model | On the PC? | What it gives BashTat | Size | Licence |
|---|---|---|---|---|
| `facebook/mms-tts-tat`, `-bak`, `-rus` | yes | the recorded Bashkir and Tatar voices | 145 MB each | CC BY-NC 4.0 |
| `Kiraminev/mms-tts-tat-tatartts-120m` | yes (if you picked it in fix_letters) | Tatar voice fine-tuned on a real speaker | 145 MB | CC BY-NC 4.0 |
| `facebook/nllb-200-distilled-600M` / `1.3B` | yes | offline translation between Bashkir, Tatar, Turkish, Russian and English (caption English; checking twins) | 2.5 / 5 GB | CC BY-NC 4.0 |
| faster-whisper `small`, `large-v3-turbo` | yes | speech-to-text; strong for Turkish and Russian, weak for Tatar/Bashkir | 0.5 / 1.6 GB | MIT |
| `stabilityai/sd-turbo` | yes | the offline painter | 4.8 GB | non-commercial |
| **`facebook/mms-tts-tur`** | no | **an offline Turkish voice**: record every Turkish word and sentence like Tatar, no Google needed | 145 MB | CC BY-NC 4.0 |
| **`sentence-transformers/LaBSE`** | no | matches sentences across 109 languages (tt and tr included): pick the best example sentences for each station, find Turkish-Tatar sentence twins | 1.9 GB | Apache-2.0 |
| `stabilityai/sdxl-turbo` | no | better offline pictures than sd-turbo, but about 3-5x slower on this PC | 7 GB | non-commercial |

**My recommendation, in order:**
1. **`facebook/mms-tts-tur`**: Turkish Mind gets its own recorded voice, offline, the same way as
   Tatar (one evening of recording, like the Tatar gaps). Turkish is MMS's well-supported language, so
   expect it to sound better than the Tatar voice. Then Google is no longer needed for Turkish.
2. **LaBSE**: with 13,780 Turkish sentences, a station should show the sentences that fit it best,
   not the first ones. LaBSE scores that offline in a few minutes for all three Minds.
3. **Keep painting with FLUX online** while the daily minutes last, and sd-turbo when offline.
   SDXL-Turbo is only worth its 7 GB if you paint a lot offline.

**Large language models (chatbots) on this PC:** a 4B model in Ollama ran slowly and got Tagalog wrong
earlier (December 8). Turkish is a big language, so a small model does better there, but on this
processor expect about 2-5 words a second. Use one only for English-side jobs (explaining grammar,
writing prompts), never as the authority for Tatar or Bashkir: your teacher, Wiktionary and the
palace come first.

**How to add a model** (online once, then offline forever):
```
python -c "from huggingface_hub import snapshot_download; snapshot_download('facebook/mms-tts-tur')"
```
After that the tools load it with `HF_HUB_OFFLINE=1` (the .bat files set this), so they never go online.
