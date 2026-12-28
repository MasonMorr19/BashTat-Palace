# AGENTS.md — BashTat Palace (Bashkort, Tatar, Turkish and Russian Minds)

Guide for coding agents (Codex, Claude Code, …). The README is the full manual, ARCHITECTURE.md explains the design decisions; this is the short version.

## What this is
One memory-palace app for three Turkic languages and Russian: **Bashkort Mind** (Bashkir), **Tatar Mind**, **Turkish Mind** (codename Gül) and **Russian Mind** (the shared walks, `palaces/russian`).
**This repository is PUBLIC.** Sister project: **Diwa ng Tahanan** (Tagalog Mind), a separate repo.

## Layout
- `palaces/bashkir`, `palaces/tatar`, `palaces/turkish` — each palace's source data, audio clips (`audio_*`) and pictures. `palaces/tatar` has its own vault (`tools/vault.py`); Turkish comes from the Türkiye Vault (`tools/turkish_vault.py`).
- `app/data/<palace>/` — words, lexicon, loci, pook (Perches), verbs, channels, my_words, texts (mostly generated). `app/data/shared/` — Peace Gate, endings, practice.
- `explorer/` — **the one app** (browser): `index.html`, `app.js` (rooms in `ROOMS`), `data.js` (generated). Run `BashTat.bat` → `tools/serve.py` on http://localhost:8600. `web/bashtat.html` = one-file offline copy (generated).
- `app/app.py` + `streamlit_app.py` — the older Streamlit app (still runs; every room also exists in the browser app).
- `net/` — BashTat Net graph (`tools/build_net.py`, Neo4j export, offline viewer).
- `tools/` — builders (`build_explorer.py`, `build_perches.py`, `build_net.py`, `build_turkish_mind.py`, `build_tatar_mind.py`, `corpus.py`, `import_words.py`, `forms.py`), voices (`bashkir_voice/`, `tatar_voice/`, `turkish_voice/`), pictures (`paint/`), live captions (`live_subs/`).
- `*.bat` at the root — Windows helpers (record, paint, hunt texts, import words, push, captions). `make_shortcuts.ps1` puts them on the Desktop.
- `corpus/open/` (committed, needs source + licence) vs `corpus/private/` (git-ignored); `inbox/` word inbox; `docs/` plans and recipes.

## Run the checks before you say "done"
```sh
python3 tools/check.py
python3 -m unittest discover -s tests          # needs: pip install -r requirements.txt av numpy
python3 tools/build_explorer.py --check        # after ANY data or picture change: run without --check first
python3 tools/build_perches.py --check
python3 tools/build_net.py --check
python3 tools/build_turkish_mind.py --check
python3 tools/build_tatar_mind.py --check
python3 tools/turkish_vault.py check
python3 tools/build_verbs.py --check
python3 tools/build_channels.py --check
python3 tools/build_vr_audio.py --check
python3 tools/import_words.py --check
python3 tools/corpus.py --check
(cd palaces/tatar && python3 tools/vault.py check)
node --check explorer/app.js
```

## Rules
1. **Public repo.** No personal notes, private people, copyrighted book text, private texts or their clips, tokens or secrets. Ask the owner before adding any real person's or institution's name.
2. **Edit the source, then rebuild.** Never hand-edit generated files (`explorer/data.js`, `web/bashtat.html`, `net/bashtat_net.*`, generated `app/data` files); each builder has `--check`, which CI runs. Builders are idempotent.
3. **Small steps.** One idea per commit, a branch and PR per change; merge only when CI (`health`, `tests`) is green.
4. **Update `README.md` in the same PR** as any change to what the app can do, and run `python3 tools/readme_counts.py` to refresh its numbers.
5. **Sources.** Confirm a language or culture fact in two independent sources and say where it comes from. Apertium auto-twins can be wrong: check new twins.
6. **Peace first.** Every war or conflict thread ends on a peace word (тыныслыҡ / тынычлык / barış).
7. **Offline first.** No CDNs; it must work behind a VPN on an old laptop. Desktop layouts use most of the screen width.
8. **Turkish station ids** `st_tr_NN` are walk-global: inserting a station shifts ids, so rename pictures (+ `index.json`) and renumber `net/station_ocm.json`.
9. **`tools/serve.py` safety**: POST and private reads only for its own page (Host/Origin check, JSON only); ▶ jobs only from the `JOBS` list; private files never served as files. Keep it that way, with tests.
10. **Long jobs on the PC** (audio, painting, downloads) run in a visible titled window with progress and time left, logged to a file. `.bat` files keep CRLF line endings.
11. **Git.** Work on your own branch and open a PR; never push to `main`, never force-push, never commit `corpus/private/`, `texts_private.json` or their clips.
12. Ask before anything that can't be undone or goes public.
13. **Two laptops.** Read `docs/shared-mind.md` first: what is happening now and what is next. Before a heavy job, read `docs/two-laptops.md`: which laptop does what, and how to avoid doing a job twice.
14. **No merge clashes.** Before changing a folder, run `python tools/who_else.py <folder>`. If a branch holds unmerged work there, build on it or wait. One session at a time in `app/vr-expanding-world`. Merge `origin/main` into your branch before you open a pull request. The six habits are in `docs/two-laptops.md`.
