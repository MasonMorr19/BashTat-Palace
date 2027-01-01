# PR #205 integrated feature review · 1 January 2027

Candidate: [Night Train and The Rider at the Edge](https://github.com/MasonMorr19/BashTat-Palace/pull/205), commit `9342c5a18ca92b94aaa5388a023a17eac5be773f`, based on main `53318d6e9390ad54eb93870686707ee0cacd56b7`. Rider #201 is part of its ancestry. This separately reviewed candidate remained a draft; no merge was performed.

| Verification | Exact result |
|---|---|
| GitHub Health + Tests | 4/4 completed successfully |
| Road to Peace integration Python wrapper | 7/7, success |
| Rider integration Python wrapper | 4/4, success |
| Actual isolated Chrome late-route play | 155/155, no failures; 28 real lantern clicks; gates 4–8 completed, includes Night Train gate 6 |
| Actual isolated Chrome main world gateway | 15/15, no failures |
| Rider desktop real browser | 23/23, seven rooms, spatial sound positions/caption text, practice and curator; no page exceptions |
| Simulated WebXR headset, Chrome | 11/11, both mocked controllers and interaction; no page internet resource requests or exceptions |
| Clean source checkout | Exact HEAD unchanged, no tracked or untracked source changes in target paths after tests |

Total 215 explicit desktop/simulated/Python assertions in this run, excluding CI; wrapper may run other unit suites internally. Late-route play ran 46 seconds; Rider printed 61 fps for a short browser sample, not a performance certification. Actual headset, controllers, audible output, sustained frames and user learning not proved. No new voice service requests or credits. Test logs and app captures retained in the local G-G workshop. A private local review launcher returned HTTP 200 for Night Train, Rider and main world; it links to both published-source experiences but does not unify learning records or expose a public LAN service.

Use project test files in the exact draft candidate, e.g. `python -B -m unittest discover -s tests -p 'test_road_to_peace.py' -v`; `python -B -m unittest discover -s tests -p 'test_perch_story.py' -v`; `node app/vr-expanding-world/road-to-peace/tests/play.mjs <work-folder> <unused-port> late`; `node app/vr-expanding-world/road-to-peace/tests/world.mjs <work-folder> <unused-port>`; `node app/perch-stories/ufa_salawat/tests/play_vr.mjs`; `node app/perch-stories/ufa_salawat/tests/headset_vr.mjs <work-folder>`. Existing tests are written for Chrome on Windows and isolated profiles; keep generated receipts out of existing source.

## Open gates
- The README description in the feature branch still refers to seven gates; correct it to eight after verifying wording, as gate 6 currently has no corresponding Palace room.
- Physical Quest Touch/head pose, height, motion comfort, recenter, safe exit, audible picture+sound and PS4 actual controller separate.
- Native Bashkort and Russian reviews and clear distribution rights for voices, especially noncommercial Meta MMS and omitted Microsoft narration.
- Review merged result CI after a future explicitly authorized merge. No changes to main or to hosted site in this record.
