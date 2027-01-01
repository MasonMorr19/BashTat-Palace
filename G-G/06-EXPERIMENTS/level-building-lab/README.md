# BLUE ATLAS · Level-building lab

These are two original standalone HTML prototypes with synthetic events, schematic graphics and a dated review snapshot. They do not integrate into the live Palace app.

- [Shared level-building handbook](../../../docs/blue-atlas-level-building.md) (also mirrored in Diwa ng Tahanan).
- [Design Lab](design-lab/BLUE%20ATLAS%20-%20Design%20Lab.html): three design languages, a schematic Geo Lab, Pulse, TV storyboard and recorded evidence desk.
- [Pulse of Knowledge](pulse-of-knowledge/BLUE%20ATLAS%20-%20Pulse%20of%20Knowledge.html): seven existing anchor IDs, twelve invented events, five invented illustrative threads, optional reviewed sample metadata.
- [Design QA receipt](design-lab/Design%20Lab%20QA.json): 18 local Chrome checks.
- [Pulse QA receipt](pulse-of-knowledge/Pulse%20QA.json): 24 local model/Chrome checks.

Download the respective HTML file and open it locally in a browser; no install or external requests are needed (external source links are optional). GitHub's file view is not an application preview. For the Pulse import use [the invented example](pulse-of-knowledge/pulse-approved-example.json). Do not import unreviewed vault contents.

To repeat the prior Windows tests, use a disposable copy of this folder with Node providing WebSocket and Chrome installed in the standard Program Files location. Run `node "Design Lab QA.cjs"` from design-lab or `node "Pulse QA.cjs"` from pulse-of-knowledge. Tests write receipts/screenshots in the local folder. On other operating systems adjust the Chrome path first and record the environment. No paid external API, real map, new rendered movie, real vault, or physical Quest was tested. Never publish private screenshots or progress. The repository references are review candidates, not installed tools.

All figures are a snapshot of the 2027-01-01 experiments, not current live CI status.

Recording list for this lab: [Words to record](../../05-AUDIO/WORDS-TO-RECORD.md).
