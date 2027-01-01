// node build.mjs --repo PATH-TO-BashTat-Palace --scene FOLDER-WITH-level.glb-AND-still.jpg --out LEVEL-FOLDER   Reads the repo, never writes to it.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const arg = k => process.argv[process.argv.indexOf('--' + k) + 1], repo = arg('repo'), sc = arg('scene'), out = arg('out'), sha = b => crypto.createHash('sha256').update(b).digest('hex');
const net = JSON.parse(fs.readFileSync(path.join(repo, 'net/bashtat_net.json'), 'utf8')), w = net.nodes.find(n => n.id === 'ba:ағас'); if (!w || !w.gloss.includes('tree')) throw Error('ba:ағас is not tree in BashTat Net');
if (!net.edges.some(e => e.a === w.id && e.b === 'perch:bashkir:ufa_salawat' && e.room === 'path')) throw Error('The Net no longer places ағас in the ufa_salawat path room');
const glb = fs.readFileSync(path.join(sc, 'level.glb')), still = fs.readFileSync(path.join(sc, 'still.jpg'));
const level = { schema: 'blue-atlas-level-draft-v1', level_id: 'ba-ufa-tree-study', revision: 1, status: 'draft', language: 'ba', place: { name: 'Ufa overlook study path', geography: 'imagined-study-space' },
  anchors: [{ anchor_id: 'ufa_salawat:path', word_id: 'agas', net_id: w.id, surface: w.text, gloss_en: 'tree, wood', target_sense: 'tree', source: { repository: 'MasonMorr19/BashTat-Palace', path: 'net/bashtat_net.json', review: 'source-backed; fluent review pending' }, image: { description: 'Leaning tree holding a book in its branches', kind: 'original mnemonic illustration', asset: 'assets/level.glb', sha256: sha(glb) }, interaction: 'inspect, reveal, hide, recall, retry', prompt: 'What is the Bashkort word for tree?', audio: null }],
  tethers: [], rehearsal: { initial_days: [0, 1, 3, 7, 14, 30], progress_storage: 'local-only' }, gates: { source: 'draft', linguistic: 'pending', rights: 'pending', desktop: 'simulated only', mobile: 'simulated only', physical_quest: 'pending' } };
const safe = s => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--').replace(/\n\/\/# sourceMappingURL.*/g, '');
let h = fs.readFileSync(path.join(import.meta.dirname, 'page.html'), 'utf8');
for (const [k, v] of [['STILL', 'data:image/jpeg;base64,' + still.toString('base64')], ['LEVEL', JSON.stringify(level).replace(/</g, '\\u003c')], ['GLB', glb.toString('base64')], ['AFRAME', safe(fs.readFileSync(path.join(repo, 'app/vr-expanding-world/aframe.min.js'), 'utf8'))]]) h = h.replace(`/*${k}*/`, () => v);
fs.mkdirSync(path.join(out, 'assets'), { recursive: true }); fs.writeFileSync(path.join(out, 'index.html'), h); fs.writeFileSync(path.join(out, 'level-draft.json'), JSON.stringify(level, null, 2)); fs.copyFileSync(path.join(sc, 'level.glb'), path.join(out, 'assets/level.glb'));
console.log('index.html', Buffer.byteLength(h), 'bytes');
