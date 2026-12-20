# Working offline, the painter, and Hugging Face tools

A plain guide for the owner's laptop (Ryzen 5 3500U, built-in Vega 8 graphics, 22 GB RAM, no
NVIDIA card, so everything runs on the processor). Written 2026-12-20 from what is actually on the
PC; sizes are measured, speeds are from one test each, so treat them as rough.

## 1. The painter in one example

You open **paint.bat**. A page opens at http://127.0.0.1:8766 (only this PC can see it). Each card is
one locus or pook place, for example *Galata KÃ¶prÃ¼sÃ¼ â€“ Galata Bridge*, with a prompt written for it
from the vault (Rose's colours, a calm scene, no war). You can edit the prompt, then press:

| Button | Painter | Where it runs | Test on 2026-12-20 | Cost |
|---|---|---|---|---|
| ðŸ’» Paint | `stabilityai/sd-turbo` (already downloaded, 4.8 GB) | this laptop, **offline** | 111 s for the first picture, 512Ã—512 | free, forever |
| â˜ï¸ Paint online | `black-forest-labs/FLUX.1-schnell` (Hugging Face Space) | Hugging Face's GPU | 21 s, 768Ã—768, nicer | free minutes each day on your account, then it stops for the day (never charges) |

The picture is saved as `palaces/<palace>/pictures/<id>.jpg` and the prompt, seed and time in
`pictures/index.json` next to it. **Again** paints the same prompt with the next seed. Pictures stay on
the PC: `.gitignore` keeps them off GitHub unless you choose otherwise.

How it works, simply: the prompt is text; the model starts from random noise (the *seed*) and, in one
step (SD-Turbo) or four (FLUX), turns the noise into a picture that matches the text. Same prompt +
same seed = same picture, so a picture can always be made again.

Tips for good loci pictures: name the landmark *and* what makes it unique (the online test drew a
Budapest-like chain bridge until "Galata Tower, Golden Horn, fishermen on the bridge" were named);
put one Rose detail in every prompt (a rose, rose-coloured light) so every room ties back to her;
keep scenes peaceful.

Licences: SD-Turbo is Stability AI's community licence (personal and non-commercial use is fine);
FLUX.1-schnell is Apache-2.0.

## 2. What works with no internet

| Task | Offline? | How |
|---|---|---|
| Both apps (Streamlit and the browser page) | yes | `run_app.bat`, `open_browser_app.bat` |
| Painting | yes, with ðŸ’» | `paint.bat`; to make sure nothing reaches for the internet, run `set HF_HUB_OFFLINE=1` in the window first |
| Recording Tatar and Bashkir clips | yes | `record_audio.bat`, `fix_letters.bat` (MMS voices are on the PC) |
| Turkish verb sheet, vault build | yes | `build_turkish.bat` |
| Importing words and sentences | yes, once `..\open_data` is filled (it is now) | `python tools\import_open.py --src ..\open_data` |
| **Commit** | **yes** | git keeps commits on the PC |
| **Push** | **no**: needs the internet once | push later; nothing is lost while you wait |
| Finding media, testing streams, online painting, Google voice | no | need the internet by nature |

### Commit offline, push later

```powershell
cd C:\Users\morri\Desktop\bashtat_git\bashtat_main
git status                      # what changed
git add -A                      # take everything (pictures are ignored on purpose)
git commit -m "What I did, in a few words"
```

Do this as often as you like with no internet. When you are back online:

```powershell
git push -u origin media-turkish   # or the branch name git status shows
```

then open the pull request on GitHub. `push_recordings.bat` does the same for recordings in one
click (it makes its own `recordings-<date>` branch and never touches `main`).

## 3. Hugging Face models already on this PC (16 GB in `%USERPROFILE%\.cache\huggingface\hub`)

| Model | Size | What it does for us | Used by |
|---|---|---|---|
| facebook/mms-tts-tat, Kiraminev/mms-tts-tat-tatartts-120m | 0.14 GB each | Tatar voice, offline | `tools/tatar_voice` |
| facebook/mms-tts-bak | 0.14 GB | Bashkir voice, offline | `tools/bashkir_voice` |
| facebook/nllb-200-distilled-600M and 1.3B | 2.3 / 5.1 GB | translation between 200 languages, including Turkish, Tatar, Bashkir and English, offline | `tools/live_subs` |
| faster-whisper small and large-v3-turbo | 0.45 / 1.5 GB | speech to text (subtitles for TV and radio) | `tools/live_subs` |
| GigaAM Bashkir and v3 (ONNX) | 0.2 GB each | Bashkir and Russian speech recognition | `tools/live_subs` |
| failed09/bashkir-lid-multiclass | 0.01 GB | tells Bashkir from Tatar and Russian | `tools/live_subs` |
| stabilityai/sd-turbo | 4.8 GB | offline painter | `tools/paint` |

## 4. What I would add next (my recommendation, in order)

1. **Turkish voice offline: `facebook/mms-tts-tur`** (291 MB repo, of which the model is about
   0.14 GB; CC BY-NC 4.0, fine for personal study; same family as the Tatar and Bashkir voices).
   It ends the dependence on Google for Turkish and costs nothing. Honest caveat:
   MMS voices are clear but flat; Google's Turkish voice sounds more natural, so keep Google as an
   option and let the offline voice fill gaps.
2. **Translate the sentences offline with NLLB (already on the PC).** Every Tatar and Bashkir sentence
   can get a Turkish line and every Turkish sentence a Tatar line: a three-way bridge between the
   Minds. Mark these "machine, unchecked" (they will have mistakes).
3. **A local LLM through Ollama (installed, no model yet).** On this CPU, a 3â€“4 B model is practical
   (about 2â€“3 GB download, a sentence in a few seconds); 7â€“8 B models work but are slow. Good for
   Turkish (making easy practice sentences from the 440 palace words, checking a verb sheet line,
   explaining a sentence). **Weak for Tatar and Bashkir**: small models know little of either, so use
   it only for Turkish, and never as the source of truth. Example once a model is pulled:
   ```powershell
   ollama serve                     # leave this window open
   ollama run <model> "Write 5 easy Turkish sentences with 'barÄ±ÅŸ' and 'gÃ¼l', with English."
   ```
4. **Painting on the laptop, faster:** SD-Turbo at 512Ã—512 is the right size for this CPU. Bigger
   models (SDXL, FLUX) need a graphics card; use â˜ï¸ online for those. A later option is an ONNX or
   OpenVINO export of SD-Turbo, which can roughly halve the time on a Ryzen, but measure first.

### How to get any Hugging Face model (once, online)

```powershell
python -m pip install -U "huggingface_hub[cli]"   # gives the hf command
hf auth login                                    # paste a READ token from huggingface.co/settings/tokens
hf download facebook/mms-tts-tur                 # into the same cache; then it works offline
```

Before downloading, read the model card: the **licence**, the **size** (Files tab) and whether it
needs a GPU. Prefer models that list `tat`, `bak` or `tur` on the card and were made with native
speakers' data (for example Mozilla Common Voice). Keep tokens private: never paste one
into a file in this repo.

Every war or conflict thread ends on a peace word: **barÄ±ÅŸ** (Turkish), **Ñ‚Ñ‹Ð½Ñ‹Ñ‡Ð»Ñ‹Ðº** (Tatar),
**Ñ‚Ñ‹Ð½Ñ‹ÑÐ»Ñ‹Ò¡** (Bashkir), **kapayapaan**. Rose binds them.
