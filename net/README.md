# BashTat Net

One offline graph over every Mind (Bashkort, Tatar, Turkish, and Russian), built by `tools/build_net.py` and never edited by hand.

| File | What it is |
|---|---|
| `bashtat_net.json` | **the master**: nodes and edges, made from the palace data |
| `bashtat_net.cypher` | the same graph as Cypher `MERGE` statements, for Neo4j if you ever want it |
| `queries.cypher` | eleven questions ready to paste into Neo4j |
| `../web/net.html` | a one-file offline viewer: search a word, click to walk its neighbours; 📡 Cognate radar, 🔗 Word ladder (theme crossings cost 4 steps, so ladders prefer word-to-word links), 🧵 Daily thread, 🏝️ Theme islands and a 👣 trail kept in the browser (`bashtat-net-trail-v1`) |
| `roots.json` | hand-kept roots shared across languages, each word with its source (first: **S-L-M**, peace) |
| `station_ocm.json` | hand-kept OCM themes for each Tatar and Turkish station |
| `viewer.html` | the template for `web/net.html` |

**Nodes:** a word in one language (`ba:`, `tt:`, `tr:`, `ru:`, `tl:`), an origin word (`ar:` Arabic, `fa:` Persian, `ota:` Ottoman, `trk-pro:` Proto-Turkic; label `Etymon` in Neo4j), a palace station, a Perch, a locus, an OCM theme, a root.

**Edges:**

- `at` and `in`: a word sits at a station, and a station is in a locus.
- `twin`: Tatar–Bashkir and Turkish–Tatar equivalents from Apertium. These are machine data, so they always carry `verified: false`.
- `theme`: an OCM code. Bashkir codes come from the palace itself. A Tatar or Turkish word inherits a theme from a twin, else from an identical English gloss, else from its station, and `via` says which.
- `root`: a hand-kept root shared across languages.
- `translation`: a Russian word of the shared walks or the book stations and its Bashkir, Tatar and Turkish partner (`source` names the dictionaries; `verified: true` when at least two agree).
- `origin`: the older word a word comes from, from Wiktionary etymologies (`app/data/net/etymology.json`, made by `tools/etymology.py`). One source, so always `verified: false`.
- `cognate`: the same old word alive in two Minds (Wiktionary, `verified: false`). `aspect`: a Russian verb and its perfective partner.
- `rel`: the BashkortNet relations (ISA, HAS_PART …) from the Bashkir palace.

**Run:** `python3 tools/build_net.py` (and `--check` in CI).

**Online?** You don't need it. The JSON and the viewer work offline, behind a VPN. If you ever want Neo4j's browser, paste `bashtat_net.cypher` into a local Neo4j Desktop, or into a free AuraDB instance. The graph holds only public palace words, so an online copy shows nothing private.

**Obsidian:** `python3 tools/net_obsidian.py` (or `net_obsidian.bat`) writes the graph as a vault in `obsidian/BashTat Net/` (git-ignored): one note per node, `[[links]]` both ways, tags for Obsidian's graph groups, and your own `## My notes` kept on every rebuild. See the README section "Neo4j, Obsidian or the viewer".
