# BashTat Net

A shared word network over both palaces, built by a script, never edited by hand (step 6 in `docs/PLAN.md`).

- **Node**: one word in one language, id `ba:<word>` or `tt:<word>`, with gloss, root, theme (OCM code) and beats.
- **Edge**: a link between two nodes. Kinds: `twin` (same meaning, Bashkir and Tatar), `root` (same root), `theme` (same OCM code).
- Every `twin` edge carries `verified: false` until it is confirmed in two independent sources.

It grows out of the existing `bashkortnet.py` module in the Bashkir app.
