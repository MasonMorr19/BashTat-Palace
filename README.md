# BashTat Palace

**BashTat** (БашТат) is one app with two memory palaces: **Bashkir** and **Tatar**. Each palace keeps its own folder, vault and voice. **BashTat Net** links twin words across the two, and **BashTat Explorer** is the app that opens both.

Status: both palaces are in. **Tatar** (`palaces/tatar/`, from tatar-memory-palace at 5388755) and **Bashkir** (`palaces/bashkir/`, from Bashkort_Dictionary at d199e95 and Basqort at fef5fc7). Next: a Bashkir Obsidian vault, then BashTat Net and the Explorer. The full plan, terms and steps are in [docs/PLAN.md](docs/PLAN.md).

## Layout

| Folder | What it holds |
|--------|---------------|
| `palaces/bashkir/` | Bashkir palace: app from Bashkort_Dictionary, MMS-bak clips, voice tools from Basqort, later a Bashkir vault |
| `palaces/tatar/` | Tatar palace: the Obsidian "Tatar Vault", `tools/vault.py`, the Nested Hearth page |
| `net/` | BashTat Net, generated word network across both palaces |
| `explorer/` | BashTat Explorer, the unified app |
| `tools/` | Repo-wide scripts: `check.py` (health check), `import_palace.py` (copy a palace in and record its source) |
| `tests/` | Tests for the repo-wide scripts |
| `palaces.json` | The manifest: which palaces exist, where they come from, whether they are imported |

## Public repo

This repo is public so Streamlit Community Cloud can run the app from it. Personal notes, private people and copyrighted book text stay out.

## Checks (required before merging)

Every push and pull request runs two GitHub checks, the same pattern as Diwa ng Tahanan:

- **health** (`.github/workflows/health.yml`): `tools/check.py` invariants, the Tatar app matches its vault, Python compiles. It posts a short report on the pull request.
- **tests** (`.github/workflows/tests.yml`): unit tests for the repo tools, the Tatar vault round trip, and the Bashkir voice maker and clips.

`main` should require both (Settings → Branches, see docs/PLAN.md). To run them on your own machine:

```
python tools/check.py
python -m unittest discover -s tests -v
```

Both need only Python 3, no packages.

## Tatar palace: how to use it

Open `palaces/tatar/Tatar Vault` in Obsidian (start at **00 Учак**), and open `palaces/tatar/index.html` in a browser for the app. After editing notes:

```
cd palaces/tatar
python tools/vault.py build    # vault -> tatar_db.json -> index.html
python tools/vault.py check    # app matches the vault? (CI runs this)
```

Details are in [palaces/tatar/README.md](palaces/tatar/README.md).

## Bashkir palace: how to use it

```
cd palaces/bashkir/app
pip install streamlit gTTS deep-translator pandas requests
streamlit run app.py
```

It plays the 1,475 MMS-bak clips where they exist. Details: [palaces/bashkir/README.md](palaces/bashkir/README.md).

## Bringing a palace in again

```
python tools/import_palace.py tatar /path/to/tatar-memory-palace
python tools/import_palace.py bashkir /path/to/Bashkort_Dictionary /path/to/Basqort
```

It copies the tracked files (never caches), writes `PROVENANCE.json` with the source commit and an md5 per file, and gives the same result when run twice. Careful: it overwrites files in the palace folder, so edit the vault here OR in the old repo, not both.

## Where things come from

- [Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary) (Bashkir app)
- [Basqort](https://github.com/MasonMorr19/Basqort) (new Bashkir edits)
- [tatar-memory-palace](https://github.com/MasonMorr19/tatar-memory-palace) (Tatar vault and app)

The originals keep working. Each import records the source commit in `PROVENANCE.json`.
