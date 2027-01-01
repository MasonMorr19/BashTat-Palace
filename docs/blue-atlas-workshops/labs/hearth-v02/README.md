# BLUE ATLAS — Fare, Memory and Hearth Loop · v0.2

A new manual-edit research experiment for the NPC Behavior Lab. Original fictional design, no paid voice calls, no live vehicle, no Palace or GitHub changes. This extends v0.1 rather than replacing it.

## the curator's idea
"What if an NPC remembers what the player actually did, rather than playing the same line every time?" The passenger's fare affects the driver’s response and the story ending. The **hearth** is the final place of peace and reflection: return to where you started, with your experience remembered.

A fare that is unpaid means **0% eligibility for a paid-fare completion**; the driver may remind the passenger, the passenger may pay, and the passport can record the actual unresolved status. A regular safe exit remains allowed, including before the terminal. Never turn simulated payment into a physical restriction on leaving or a forced transaction. At the last stop the ride ends even if the fictitious fare remains unresolved. The player can always leave at a safe passenger stop; a traffic stop at a sign is not a safe passenger stop.

## The state loop
Hearth → board → travel → pay/remind/request → detect stop sign or reach safe stop → alight early or at terminal → paid/unpaid record → return to hearth. The next journey resets the temporary memory, retaining its prior outcome only in an optional reviewed passport.

- **Sensors/rays:** a sign triggers a mandatory full stop. A stop location is a separate Area3D or gameplay event. A stop button signal latches the passenger's request.
- **Memory:** whether fare was paid, stop requested, terminal reached, journey outcome. No sensitive passenger identity needed.
- **Rules:** stop sign always obeyed; safe exit cannot occur while moving or at an ordinary traffic stop; fare state never blocks safe exit; a pending requested stop is honored before leaving for the terminal unless canceled.
- **Transition:** one event updates state, then the loop checks what is eligible next. No probabilities when a hard rule applies. V0.1's learned-or-designed weights remain useful for optional intentions, e.g. whether the driver speaks briefly or explains more.
- **R:** independently enumerate all reachable states and transitions, compare with a JavaScript reference fixture, validate safety and fare rules, export the transition matrix and session information. Later research may compare design choices using synthetic traces or consented observations, never assume invented weights describe a real people or culture.
- **Claude:** generate a separate draft performance for permitted intentions, exact speaker/line ID and review state; no spending or generation here.
- **Godot:** consume the approved intent as a movement/animation/marker cue, only after actual controller and world tests.

Five audio layers stay separate: dialogue (remind, acknowledge, farewell); vehicle (move, idle, braking); environment (traffic/rain); interaction (stop button/door/coin); human (passenger footsteps). This experiment is silent; sound labels are cues only.

## Try it
Open index.html locally. Board, refuse/leave payment unresolved, request a stop, see the traffic sign versus passenger stop distinction, then exit and return to the hearth. Repeat with a paid fare and last-stop ending. A new board starts a fresh journey. No payments occur in this lab.

For R on Fedora, read the script and run `Rscript fare_hearth.R` in the lab folder after the bridge tests and R availability check. The independent JavaScript reference has **23 reachable states, 253 state/event transitions**, and four different outcomes (paid early, unpaid early, paid terminal, unpaid terminal). The R script was run on 31 December 2026 with R 4.5.2 on Windows and agrees with every row.

## Copy/paste manual prompt
> Work only in this synthetic lab. Run base R if available, verify all 253 transitions against the reference fixture, and explain how fare state changes the driver's permitted dialogue and endings. Propose one additional everyday NPC behavior where a prior event changes an optional response (a passenger asks twice, a missed stop, a ticket scan, or a remembered travel request). Preserve all safety guards and show how the new loop returns to the hearth. Return exact changes, expected results, and a short changelog. Do not publish, edit the Palace, model physical coercion, use real payments, or generate recordings.

## Manual changelog
- v0.1: weighted choices across nine scenarios/three fictional personalities, 432 context combinations, tested JavaScript.
- v0.2: separate finite state machine for a complete trip, fare memory, stop-request latch, mandatory traffic stop, early/terminal alighting, four passport outcomes and return to hearth. JavaScript reference traversal tested; R parity test prepared but not run.
- v0.2.1: a waiting stop request must be honored or canceled before the terminal from **every** moving or stopped phase. Before, the driver could go straight from riding, or from a traffic stop, to the terminal and skip it. Both languages had the same gap, so comparing them could not show it; each test now states the rule itself. Two impossible states are gone (25 to 23 states, 275 to 253 transitions).
