# Public V58 checkpoint QA (2026-12-27)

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
