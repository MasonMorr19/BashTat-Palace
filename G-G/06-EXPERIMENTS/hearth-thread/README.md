# G-G · The Hearth & Thread Method (BLUE ATLAS)
**Proposal / first playable rehearsal prototype · 1 January 2027**

## Inspiration and limits
Anthony Metivier, [Method of Loci: How to Memorize Anything (Permanently)](https://youtu.be/iOVr7K7x6Bo?is=9rwPjffhbF7vt4GP), published February 12, 2026 (as shown in the provided video screenshots). The screenshots depict individual markers placed across a familiar route, connected by a colored path; the [companion article](https://www.magneticmemorymethod.com/method-of-loci/) explains his use of spatial cues, imaginative associations, and revisiting loci in varying sequences. The full video transcript was not accessible, so this is an adaptation of the article and screenshots, not a transcript or a complete video review. His interpretation of Aristotle is attributed to him, not a historical certainty. We do not promise permanent memory.

Research supports deliberate mnemonic training, retrieval practice and spaced learning: [Dresler et al., 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5439266/), [Wagner et al., 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7929507/), [Roediger and Karpicke, 2006](https://pubmed.ncbi.nlm.nih.gov/16507066/), and [Cepeda et al., 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/). These papers do not establish that our VR app is better than paper or guarantee that any particular schedule is optimal.

## The method we are making our own
| Concept | Meaning and gameplay |
|---|---|
| Hearth | An already familiar starting point. Home, a remembered walk, or a personal place: learn the route first, with no vocabulary load. |
| Anchor | A stable locus with a recognizable position and one object/landmark. The ID stays unchanged across paper, phone, desktop, VR and versions. |
| Tether | A personally memorable scene, movement, sound cue or association attached to that anchor. It links the meaning and word; it is not a translation or pronunciation authority. |
| Thread | An ordered route connecting anchors; visible guidance during learning, optional during recall, hidden during independent tests. |
| Recall | Say the word or meaning before showing the answer; self-grade honestly. Do not award recall credit for merely recognising a displayed answer. |
| Rehearsal | Return to the word after a delay; traverse forward, backward, alternate stations, then shuffle to reduce order dependence. |
| Bridge | Apply the word to a new scene or sentence, recall it away from the headset, and optionally study cognates through verified sources. The bridge measures transfer, not just recognition. |

A familiar physical route may be a better starting point than a newly invented one. For locations the learner has not visited, first learn the layout physically or virtually and check the order from memory. A gorgeous landscape is not evidence of learning.

## Pilot: Ufa, Salawat Yulayev monument
Seven existing room IDs from [app/data/bashkir/pook.json](https://github.com/MasonMorr19/BashTat-Palace/blob/53318d6e9390ad54eb93870686707ee0cacd56b7/app/data/bashkir/pook.json) in the reviewed BashTat public corpus. This source records project meanings, not fresh native-speaker verification. Use one word per locus to begin. The original symbolic motifs below are proposed, not actual landmark geography.

| Anchor | Word | Source meaning | Suggested tether |
|---|---|---|---|
| 1. Eagle's eye | ҡала | city | An eagle circles a miniature city of tiny lit buildings. |
| 2. Entrance | халыҡ | people/nation | A crowd gathers at the stair; every face lights a lantern. |
| 3. Path | ағас | tree/wood | A wooden bench grows roots and turns into a leafy tree. |
| 4. Centre | иркенлек | freedom | A golden ribbon opens into a wide, unfenced horizon. |
| 5. Close-up | таш | stone/rock | A cold granite stone glows when touched. |
| 6. Listen | ел | wind | A ribbon bends toward the river as the wind rises. |
| 7. View | тыныслыҡ | peace | Two lanterns slowly settle beside one another; the river becomes still. |
 
### rehearsal sequence
1. Explore the route, then sketch it from memory on paper; no scores for viewing or clicking.
2. Encode one cue at each anchor; replace proposed tethers with images you personally recall.
3. Close the map. Recall forward, then reverse, then alternate odd/even or shuffle. Cue mode gives a location; independent mode gives only the word or gloss in random order.
4. Say/type an answer before revealing it. Grade Again (miss), Hard (effort or hint), Good (unaided correct). A hint never earns a Good. Separate production and comprehension, and place-cued vs independent outcomes.
5. Suggested rehearsal intervals: 10 min after miss, one day, three days, seven, fourteen, thirty days after successive unaided due reviews; a Hard review delays mastery. These are prototype heuristics, not validated optimal spacing. Early practice logs a trial without advancing a due date. No "permanent" badge.
6. Revisit the real or imagined route without any screen, then use the target in a new context; use a verified sentence/recording when available. Record transfer separately. Example: recall ел from the river, then encounter it in a different weather or travel scene. Do not invent source translations.

## Cross-platform implementation
- Obsidian or source dictionary holds authoritative text and stable IDs. The prototype contains only seven existing words and their source labels.
- Portable paper: blank route sketch, numbered anchors, a covered answer key, rehearsal date and self-grade. Phone/desktop: offline HTML, due review, optional local personal tether, private export. Quest: same IDs, anchored objects and cues. No private data is committed.
- R analysis: metadata-only local CSV columns `timestamp,card_id,station_id,direction,mode,grade,hint,scheduled,latency_ms,next_due`; chart unaided delayed recall by mode/day, compare anchor-cued and independent performance and review burden. Avoid asserting causality from self-selected trials. For a more controlled comparison, use matched word groups, counterbalanced paper vs VR, equal study time, independent delayed test at 1/7/30 days, disclose missing sessions; measure enjoyment separately.
- NPC behavior: guide asks, waits, gives one cue only on request, then responds to self-grade; no model guessing fluency. Use existing accessible controllers and quiet study mode. Audio layers remain independent; no new recording or credits required.
- Any future cross-device export flows through the reviewed G-G/Mind Mesh snapshot, not a live public database. Personal tethers and recall records remain private by default, and should not be committed to GitHub or synced live. The prototype is isolated from production VR/hosted site.

## Claude handoff
Read this brief and the standalone `index.html`. Start with this small pilot before adding Ufa, Kazan, Istanbul, Pasig/Bulacan and other regions. Use original art; do not copy Metivier's trident/diagram or embed his video without separate permission. Preserve the existing seven room IDs and source wording. Build a seven-stop scene in a separate branch only after the owner learns the route, confirms independent recall, and approves staging. For audio, use existing exact-reviewed assets or stay caption-only; no private voice upload, new credits or public release. Define a test for route ordering, disabled cues in independent recall, revealed answer only after attempt, hint grade cap, due intervals, reload/export, and actual Quest/PS4 navigation. Report software tests separately from human retention and linguistic review.

## Software evidence
Run `node --test G-G/06-EXPERIMENTS/hearth-thread/test.mjs` or `python tests/test_hearth_thread.py`. The isolated prototype's ten Node tests passed, including a mock-DOM UI controller smoke test, and the Python source-parity wrapper passed both checks. The UI script parsed and references matched. Browser visual/interaction testing was not available in the development environment; actual learning and VR outcomes remain untested. The draft proposes allowing only the offline prototype and its documentation/tests in the next reviewed snapshot upon approval. The existing main allowlist and production runtime stay unchanged until review; private exports remain excluded.
