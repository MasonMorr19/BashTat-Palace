# Why it is built this way

1. **The lesson is a walk over a graph.** Words are nodes; cousin, same meaning, root, theme and place are typed links. The Turkic languages share roots and regular sound changes, so a link teaches more than a list. `build_data.py` stops with an error if the journey claims a link the net does not hold.
2. **Places are hubs.** Star (йондоҙ) and peace (тыныслыҡ) have no direct link. Both are kept at Shulgan-Tash cave, so the shortest way between them is two steps through a place. That is the memory-palace idea shown by the data.
3. **Rules and pictures are separate.** `journey.js` has no drawing and runs in plain Node tests. `world.js` knows no rules. `game.js` joins them.
4. **One `choose()` for every input.** Mouse, touch, keys, screen-reader buttons and headset controllers all call it, so they cannot drift apart.
5. **Free flight uses a trimmed net:** up to 8 links a star, no dead ends. 26 of its 777 stars have no way to peace; the page says so and offers a way back.
6. **Plain scripts, no build step, no network.** It opens by double-click. It uses the VR world's own copy of A-Frame (`../aframe.min.js`).
7. **A door, not a merge.** The Road is its own page beside the VR world. `../road-gate.js` adds lanterns from outside and changes no other file's logic, so either side can be worked on alone. They share progress through the browser's own storage.
8. **The blueprint came first.** Five ideas from the December 23 sheet *BashTat Net: ten ideas* are played here: the thread home, your night sky, the sound detective, can you get there, and twins that lie.
9. **Mistakes teach.** A wrong lantern shows what it really means, and a missed word returns tomorrow. No timers, no lives.
