# BashTat app (Bashkort Mind · Tatar Mind)

The enhanced memory palace app, holding both palaces. It began as a copy of
`palaces/bashkir/app` (Bashkort_Dictionary's `bashkir_memory_palace_enhanced_app`),
which stays untouched as the original.

Run from the repo root: `streamlit run streamlit_app.py` (same file on Streamlit Cloud).

- `app.py`: the app. The sidebar's palace switch sets which `data/<palace>/` the rooms read.
- `data/bashkir/`: the original Bashkir JSON (words, loci, patterns, OCM, epic, Golden Light). Edit here.
- `data/tatar/`: **generated** by `tools/build_tatar_mind.py` from the Tatar Vault (don't edit by hand), except `channels.json`.
- `data/<palace>/channels.json`: the TV channels of **Bashkort Mind** and **Tatar Mind**, kept by hand. Each card has name, description, site, stream (https), source and status. The app builds a `.m3u8` playlist from the cards that have a stream.
- Bashkir voice clips are read from `palaces/bashkir/app/audio_bak/` (not copied).
- `modules/`, `utils/`: as in the original (Whisper, OCR, Neo4j parts switch on only if their packages are installed).

The field `bashkir` in every `words.json` holds the word in that palace's language.
