# BashTat Explorer

The one app that opens both palaces. **The page on your computer and the Streamlit app are the same page**, so they can't drift apart the way Diwa ng Tahanan's versions did.

## How the two versions stay the same

```
palaces/tatar/tatar_db.json  ─┐
palaces/bashkir/app/data/*   ─┼─> tools/build_explorer.py ─> explorer/data.js
palaces/bashkir/.../audio_bak ┘
explorer/index.html + style.css + app.js + data.js
        │                                   │
        ├─ open index.html on your computer  └─ streamlit_app.py puts the same four files
        │  (works offline)                      into one page for Streamlit
```

- `streamlit_app.py` contains **no app code**. It reads `index.html`, inlines `style.css`, `data.js` and `app.js`, and shows it. A test (`tests/test_explorer.py`) checks the Streamlit page holds exactly those files.
- Change a room once, in `app.js`, and both versions get it.
- `data.js` is generated. Never edit it by hand: edit the vault or the palace data, then run `python tools/build_explorer.py`. CI fails if it is out of date.
- Clips: on your computer they play from `palaces/bashkir/app/audio_bak/`; on Streamlit they play from this public repo on GitHub. Same file names.

## Run it

- **On your computer:** double-click `explorer/index.html` (no install), or `streamlit run streamlit_app.py` from the repo root.
- **Streamlit Community Cloud:** New app → this repo, branch `main`, main file `streamlit_app.py`. `requirements.txt` at the root needs only `streamlit`.

## What v0 has

- Palace switcher: Башҡорт (Bashkir, green) or Татар (Tatar, rust).
- Walk: wings → stations → word cards in large type. Bashkir wings are the 8 loci (Өфө, Шүлгән-Таш...), Tatar wings are the 14 zones of the Nested Hearth.
- **Beats** under each word (the home-practice chunking rule): рәхмәт → рәх-мәт, һаумыһығыҙ → һау-мы-һы-ғыҙ. Made automatically; a checkbox hides them.
- ▶ Listen on all 190 Bashkir words (MMS-bak). Tatar words say "No clip yet" until the Tatar clips are made (plan step 8).
- Tatar stations show the seal (root, peg, statue, action, sentence), lines to say, listen and speak prompts.
- Search by word or English. Lanterns: mark a station as walked; they only add up, there are no streaks.

Next: the Twins room once BashTat Net exists (plan step 6).
