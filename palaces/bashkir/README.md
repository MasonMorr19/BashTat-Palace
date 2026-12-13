# Bashkir palace

Copied (not moved) from the original repos, which keep working. Sources and commits are in `PROVENANCE.json`.

| Folder | What it is | From |
|---|---|---|
| `app/` | The Streamlit app "The Memory Palace of Bashkortostan": Ufa loci, Ural-batyr epic room, Golden Light, OCM codes, BashkortNet, spaced repetition | Bashkort_Dictionary `bashkir_memory_palace_enhanced_app` |
| `app/audio_bak/` | 1,475 Meta MMS-bak voice clips (`<md5 of text>.mp3`), `index.json`, `letters.html` (check each letter by ear) | Bashkort_Dictionary PR #6 |
| `tools/bashkir_voice/` | `make_audio_bak.py`, the clip maker (runs on the PC, skips clips that exist) | Basqort PR #6 |
| `docs/` | The Bashkir palace plan | Basqort PR #6 |
| `extras/` | Ufa memory palace page and prompts, Bashkir–America story map | Bashkort_Dictionary |
| `tests/` | Voice-maker tests, and `test_audio_bak.py` (BashTat's own: every clip matches its index entry and key) | Basqort + BashTat |

## Run the app

```
cd palaces/bashkir/app
pip install streamlit gTTS deep-translator pandas requests
streamlit run app.py
```

Those five packages are enough for it to open; the heavier ones in `requirements.txt` (Whisper, torch, OCR, Neo4j) turn on extra rooms. The app plays an MMS clip when one exists for the text, and falls back to gTTS otherwise.

## Next (plan step 5)

Turn `app/data/*.json` (190 words, 8 loci, the epic, Golden Light) into an Obsidian "Bashkir Vault" with a round-trip script like the Tatar one, so the vault becomes the master copy.
