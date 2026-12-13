# BashTat Palace

**BashTat** (БашТат) is one app with two memory palaces: **Bashkir** and **Tatar**. Each palace keeps its own folder, vault and voice. **BashTat Net** links twin words across the two, and **BashTat Explorer** is the app that opens both.

Status: foundation only. The palaces are imported in the next PRs, once their source PRs are merged. The full plan, terms and steps are in [docs/PLAN.md](docs/PLAN.md).

## Layout

| Folder | What it holds |
|--------|---------------|
| `palaces/bashkir/` | Bashkir palace: app from Bashkort_Dictionary, MMS-bak clips, voice tools from Basqort, later a Bashkir vault |
| `palaces/tatar/` | Tatar palace: the Obsidian "Tatar Vault", `tools/vault.py`, the Nested Hearth page |
| `net/` | BashTat Net, generated word network across both palaces |
| `explorer/` | BashTat Explorer, the unified app |
| `tools/` | Repo-wide scripts (`check.py`) |
| `tests/` | Tests for the repo-wide scripts |
| `palaces.json` | The manifest: which palaces exist, where they come from, whether they are imported |

## Public repo

This repo is public so Streamlit Community Cloud can run the app from it. Personal notes, private people and copyrighted book text stay out.

## Check it

```
python tools/check.py
python -m unittest discover -s tests -v
```

Both need only Python 3, no packages.

## Where things come from

- [Bashkort_Dictionary](https://github.com/MasonMorr19/Bashkort_Dictionary) (Bashkir app)
- [Basqort](https://github.com/MasonMorr19/Basqort) (new Bashkir edits)
- [tatar-memory-palace](https://github.com/MasonMorr19/tatar-memory-palace) (Tatar vault and app)

The originals keep working. Each import records the source commit in `PROVENANCE.json`.
