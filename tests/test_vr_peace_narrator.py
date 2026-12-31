"""Peace Commons with the public narrator: it waits for Continue, and the line shows in the headset."""

import shutil
import subprocess
import unittest
from pathlib import Path

VR = Path(__file__).resolve().parents[1] / "app" / "vr-expanding-world"

# Runs narrator.js and peace-commons.js together on a tiny fake page. Every timer fires at once,
# except the 15 second choice and the pose refresh, so the check takes no real time.
SCRIPT = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const dir = process.argv[1], byId = {}, timers = [];
function node(tag) {
  return {tag, style: {}, dataset: {}, attrs: {}, children: [], textContent: '', hidden: false, hasLoaded: true,
    set id(v) { this._id = v; byId[v] = this }, get id() { return this._id },
    setAttribute(k, v) { this.attrs[k] = v },
    append(c) { c.parentNode = this; this.children.push(c) },
    remove() { if (this.parentNode) this.parentNode.children = this.parentNode.children.filter(x => x !== this);
               if (this._id) delete byId[this._id] },
    setObject3D(k, m) { this.mesh = m }, getObject3D() { return null },
    getContext: () => ({fillRect() {}, fillText() {}, measureText: t => ({width: t.length * 20})})};
}
for (const id of ['peacePanel','peaceSpeaker','peaceText','peaceEnglish','peaceStatus','peaceIntervene','peaceWait','peaceClose'])
  node('div').id = id;
const world = node('a-scene-world');
const lines = JSON.parse(fs.readFileSync(dir + '/narrator/lines.json', 'utf8'));
for (const l of lines.lines) l.ready = false;   // captions only: no audio in the test
const Venues = {inside: 'hall', hallLevel: 0};
const window = {addEventListener() {}};
const THREE = {CanvasTexture: class {}, Mesh: class {}, PlaneGeometry: class {}, MeshBasicMaterial: class {}};
window.THREE = THREE;
const context = {window, THREE, Venues, console, performance, localStorage: {getItem: () => null, setItem() {}},
  document: {getElementById: id => byId[id] || null, createElement: node, querySelector: () => null, body: node('body')},
  fetch: async () => ({ok: true, json: async () => lines}),
  setTimeout: (f, ms) => { timers.push(f); return timers.length }, clearTimeout: id => { timers[id - 1] = null },
  setInterval: () => 0, clearInterval() {}, addEventListener() {}};
vm.createContext(context);
for (const f of ['peace-dialogue-data.js', 'peace-commons.js', 'narrator/narrator.js']) vm.runInContext(fs.readFileSync(dir + '/' + f, 'utf8'), context);

async function settle() {
  for (let i = 0; i < 200; i++) {
    await new Promise(setImmediate);
    const k = timers.findIndex(Boolean);
    if (k >= 0) { const f = timers[k]; timers[k] = null; f() }
  }
}
const card = () => { const e = node('a-entity'); world.append(e); return {e, draw() {}} };
const sign = () => byId.peaceCaption?.children.find(c => c.mesh);

(async () => {
  await settle();
  window.PeaceCommons.attach({key: 'hall', ix: 2700, iz: 2400, insideCards: []}, card, 'ufa');
  window.PeaceCommons.start();
  await settle();
  assert.strictEqual(window.PeaceCommons.info.state, 'prompt');
  assert.ok(window.PeaceCommons.intervene());
  await settle();
  assert.strictEqual(window.PeaceCommons.info.state, 'narrating', 'moved on without Continue');
  assert.ok(sign(), 'the line is not shown in the headset while waiting');
  assert.strictEqual(window.PalaceNarrator && byId.palaceNarrator.style.display, 'none', 'page caption covers the panel');
  window.PeaceCommons.intervene();   // Continue
  await settle();
  assert.strictEqual(window.PeaceCommons.info.state, 'done');
  window.PeaceCommons.close();
  assert.ok(!sign(), 'caption left behind');
})().catch(e => { console.error(e.message); process.exit(1) });
"""


@unittest.skipUnless(shutil.which("node"), "needs Node")
class PeaceNarratorTest(unittest.TestCase):
    def test_waits_for_continue_and_shows_the_line_in_the_headset(self):
        run = subprocess.run(["node", "-e", SCRIPT, VR.as_posix()], capture_output=True, text=True,
                             encoding="utf-8", timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
