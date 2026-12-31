# Public edition QA

- **Story walks and bus guide voice:** in desktop Chromium all four stories play to the end, every clip starts, Continue moves to the right room, leaving a room stops the voice, the bus guide speaks on boarding, and a story plays with the network off (1,456 local assets saved). Not tested on a Quest or with a controller.
- **Name and caption:** the page now says which versions it holds. The narrator's caption sits at the top right, clear of the World actions button and the main panel. Seen at 900 and 390 pixels wide in desktop Chromium.
- **Lighter streets** (`static-merge.js`): the still parts of rooms, street scenes, the tour bus, lamp posts, signs and houses are joined after they are built. Pieces drawn per frame in the busiest direction, worst of the seven stops, Balanced graphics, desktop Chromium: Ufa 550 to 270, Kazan 819 to 295, Tahanan 940 to 321. Pictures of the rooms, the bus and the streets match the old version. Room lamps, the hockey puck and a bus ride still work. Not measured in a headset, where the view is wider.
- **A Village Evening added** (place 17 of the palace rooms). Desktop Chromium: 119 of 119 rooms open with the right text and picture and return to the same spot, 14 of 14 place links, 33 of 33 village words play their clip (four of them a real speaker's, credited on screen), layers show 8, 14, 30 and 33 words, no page errors. Controllers and Quest not tested; the words need a native speaker's check.
- Joined with the palace rooms and public word recordings (PR #166). Checked in desktop Chromium: all 112 rooms open, all 21 memory stops reveal, both words play, the action menu works inside a room, entering a room closes Peace Commons, leaving returns to the same spot, and 1,017 local assets reopen with the network disabled. Controllers and Quest not tested.
- Staged from the public V58 snapshot and explicitly reviewed V64 code/asset additions only.
- JavaScript syntax, cache URL existence, new GLB container metadata / embedded-buffer references, PNG dimensions, baseline audio/data integrity and public file allowlist checked locally.
- Public caption-only dialogue, bus guide, world object and Peace Commons source paths checked.
- Original local V64 separately passed Ufa desktop browser and market interaction tests. Actual controller and Quest/headset tests remain pending. This checkpoint is prepared for a draft PR only; do not describe it as fully tested.

## Earlier checks (V58, 2026-12-27)

- JavaScript syntax check: all non-vendored top-level scripts pass.
- Isolated Chromium desktop loads Ufa and seven memory stops; no JavaScript exceptions.
- Offline service worker: 179 local assets cached. Fresh reload with network disabled succeeded.
- Offline Istanbul Sultanahmet atlas and Perch landing passed.
- Offline Ufa bus boarding, caption-only guide and safe exit passed.
- Turkish guide welcome: three distinct alternatives exhausted before repeat.
- Update after V58: 41 public computer-made clips cover the 42 words at the memory stops, and words can be revealed from where teleport lands (7 m). Checked in desktop Chromium, online and offline; not on a Quest.
- Palace rooms added: all 112 rooms open, both ways out return to the same spot in the city, and 697 public clips cover every word shown. 967 local assets cached; rooms, pictures and words worked with the network disabled. Desktop Chromium only, not on a Quest.
- No private audio or machine-specific source-index files staged.

The original full local V58 passed broader desktop/offline regression tests with 769 assets. This separate public checkpoint has deliberately reduced recording coverage (computer-made word clips only, no synthetic narration files), so it does not claim audio feature parity. Physical Quest and controller tests remain pending.
