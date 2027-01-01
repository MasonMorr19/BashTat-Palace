# BLUE ATLAS · Fictional Terminus Rule v0.3
This is the curator's alternate authored game scenario; Fare and Hearth Loop v0.2 is preserved. It is a deliberate narrative mechanic, not a statement of actual jeepney regulations, Philippine customs, or real passenger behavior. No real payments, detention or physical access rules are involved.

**Visible rule before boarding**: if you do not pay the fictional fare, ordinary alighting is eligible only at the terminus (0% at intermediate stops). Paying enables ordinary alighting at a safe permitted intermediate stop. At the terminus, ordinary alighting is enabled whether or not payment is resolved. The player's independent "Leave simulation now" control is always available and immediately returns to the hearth without a real payment, penalty or door animation.

The driver can acknowledge a request, ask for fare, continue to the terminal if unpaid and record the actual outcome. Stop signs remain mandatory safety stops, not passenger alighting locations. A fictional unpaid request can be deferred to the terminal as an explicit event. Keep VR accessibility exit, pause and physical safety separate from character behaviors.

R use case: enumerate all reachable states and verify both constraints (ordinary alighting and player autonomy) against the JavaScript fixture. Run base R `Rscript fare_hearth.R` in this folder after checking R on Fedora. Expected: 25 reachable states, 325 transitions, five ending labels: paid early, paid terminal, unpaid terminal, abandoned paid, abandoned unpaid. The game loop ends at the hearth, preserving a fictional outcome but never marking unpaid fare as paid.

Manual prompt: "Read the fictional variant, run the R test after checking the environment, and show how the exact rule alters the transition matrix relative to v0.2. Explain which transitions are zero-probability by design, not statistical inference. Keep the unobstructed leave-simulation control; no actual fares, record generation, Palace or GitHub edits. Propose only a reviewed narrative integration."

v0.3 changelog: added displayed rule; terminal-only ordinary alighting when unpaid; leave-simulation fallback; explicit request deferral; independent R fixture. JavaScript traversal verified. R execution pending.

v0.3.1 changelog: the same stop-request fix as v0.2.1 (27 to 25 states, 351 to 325 transitions; an unpaid request can still be deferred or canceled). The fare reminder no longer says safe exit is unrestricted, which contradicted this lab's rule. Run in R 4.5.2 on Windows: every row agrees.
