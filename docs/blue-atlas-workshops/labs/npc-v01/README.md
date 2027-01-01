# BLUE ATLAS NPC Behavior Lab v0.1
This is a fictional, offline experiment — not the VR runtime, an LLM, a trained model, actual driver findings, or a release. Code and weights are original synthetic teaching examples.

Open index.html in a browser. Select a driver persona and a situation; change the four pieces of context and compare permitted action weights. Click stop-button or detect-sign to see hard rules. Step draws one decision using a weighted probability; reset clears the simulated memory. The stop request is latched until a safe stopped state and an acknowledgement of completion. No doors are opened by this page.

R version: inspect actions.csv (the actions, gates and weighted features), profiles.csv (fictional personality parameters), and behavior_lab.R. After installing/verifying R on the intended research machine, open a terminal in this folder and run:
    Rscript behavior_lab.R
It uses base R, all 432 contexts and 1,296 candidate actions, independent expected.csv probabilities (generated in JavaScript), and a seeded 1,000-decision sample. R itself must be run and verified on an actual R runtime; the preliminary JavaScript fixture validation is NOT an R execution test. Run outputs are versioned in reports/.

Game loop concept (future Godot implementation, not deployed):
  sense -> classify -> check mandatory rules -> rank allowable options -> act -> remember -> next tick.
  A future raycast can detect a sign or obstacle and an Area3D can identify a safe stop; stop-button signal latches the request. The driver must stop at mandatory signs regardless of personality. A stop request persists until a safe, permitted stop, and never overrides road/door safety. A designated optional stop without requests may be passed only where permitted. Actual physical driving behavior should use deterministic validated rules rather than random actions.
  Persona influences dialogue style and optional intentions, not safety restrictions. Model distributions are designer choices, not measured human likelihoods.

Five-layer audio cues: dialogue / vehicle (idle, deceleration) / environment (traffic, rain) / interaction (stop notification or door) / human details (footsteps, shifting). Only cues are planned; no audio has been generated. Later use a reviewed script and stable voice IDs, then bring Godot animation and sound together.

Manual research prompt:
> Read this lab, inspect R inputs, run base R and compare the fixture. Explain a single difference between two fictional personas in one context, then add one new state with a strict safety gate. Preserve old cases, write tests first, and show the proposal to the curator. Do not edit the Palace, generate paid recordings, publish, or claim that designer-selected weights estimate real human behavior.

No Git changes. No network, R package installation or credential access required for the browser demo. Researcher: confirm bridge tests, work manually from an approved local copy on Fedora, and review the R output before importing any action into a real game.
