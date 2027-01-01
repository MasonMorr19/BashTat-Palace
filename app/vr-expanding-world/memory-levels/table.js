/* The word table: turn an object, rub it, hear it, think of its taste, then recall its word. */
'use strict';
{
const $ = id => document.getElementById(id), THINGS = self.WORD_TABLE, LANG = self.WORD_LANGS, KEY = 'blue-atlas:word-table:r1', calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
let log = []; try { const v = JSON.parse(localStorage.getItem(KEY)); if (Array.isArray(v)) log = v.filter(x => x && THINGS.some(t => t.id === x.id) && /^(yes|hinted)$/.test(x.result)); } catch {}
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(log.slice(-400))); } catch {} }, known = t => log.some(x => x.id === t.id && x.result === 'yes');
// Real people first, then the computer voice. The Tagalog clips live beside this page.
const TL = new Set(['banig', 'tubig', 'tsaa', 'tinapay', 'bato']);
function clip(lang, word) { if (lang === 'tl') return TL.has(word) ? { url: `voices/tl/${word}.mp3`, credit: 'Computer voice (MMS Tagalog, CC BY-NC 4.0). Not checked by a speaker.' } : null; const r = self.REAL_SPEECH?.[lang]?.[word], c = r ?? self.PUBLIC_SPEECH?.[lang]?.[word]; return c ? { url: '../' + c.url, credit: r ? r.voice + '.' : c.voice + '. Some sounds may be wrong.' } : null; }
let now = 0, feeling = null, view = null;
const t = () => THINGS[now], esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const NAMES = { word: 'Hear the word', feel: 'Feel it', hear: 'Hear it', taste: 'Taste it', real: 'Try it for real' };
function show(i, focus = true) {
  now = (i + THINGS.length) % THINGS.length; feeling = null; Senses.stop(); view?.put(t()); const x = t(), order = ['word', x.first, ...['feel', 'hear', 'taste'].filter(k => k !== x.first && x[k]), 'real'];
  $('card').innerHTML = `<div class="word" lang="${x.lang}">${esc(x.word)}</div><p><b>${esc(x.gloss)}</b>, in ${LANG[x.lang]}.${known(x) ? ' You remembered this one before.' : ''}</p>
  <div class="row" role="group" aria-label="Senses">${order.map(k => `<button data-k="${k}" aria-pressed="false">${NAMES[k]}</button>`).join('')}</div><div id="sense"></div>
  <div class="row"><button class="main" id="hide">Hide it, I will try</button><button id="next">Next thing</button></div>
  ${x.also ? `<div class="row also">${x.also.map(([l, w]) => `<button data-l="${l}" data-w="${esc(w)}" ${clip(l, w) ? '' : 'disabled'}><span lang="${l}">${esc(w)}</span><small>${LANG[l]}${clip(l, w) ? '' : ', no recording yet'}</small></button>`).join('')}</div>` : ''}<small>${now + 1} of ${THINGS.length}. ${new Set(log.filter(v => v.result === 'yes').map(v => v.id)).size} remembered. Saved only in this browser.</small>`;
  document.querySelectorAll('[data-k]').forEach(b => b.onclick = () => use(b.dataset.k)); document.querySelectorAll('[data-l]').forEach(b => b.onclick = () => { press(null); const c = clip(b.dataset.l, b.dataset.w); $('sense').innerHTML = `<p><b lang="${b.dataset.l}">${esc(b.dataset.w)}</b>, in ${LANG[b.dataset.l]}.${quiet()}</p><small>${c.credit}</small>`; play(c.url); });
  $('hide').onclick = () => quiz(); $('next').onclick = () => show(now + 1); $('card').scrollTop = 0; if (focus) $('card').focus({ preventScroll: true });
}
const quiet = () => Senses.muted ? ' <b>Sound is off.</b>' : '', press = k => document.querySelectorAll('[data-k]').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k));
const play = url => Senses.say(url).then(ok => { if (!ok && !Senses.muted) $('sense')?.insertAdjacentHTML('beforeend', '<p>This browser did not play the recording.</p>'); });
function use(k) {
  const x = t(), box = $('sense'); press(k); feeling = null; Senses.stop();
  if (k === 'word') { const c = clip(x.lang, x.word); box.innerHTML = c ? `<p>Say it back once.${quiet()}</p><small>${c.credit}</small>` : '<p>There is no recording of this word yet. A speaker needs to make one.</p>'; if (c) play(c.url); }
  else if (k === 'real') box.innerHTML = `<p>${x.real}</p>`;
  else if (k === 'feel') { const [surface, text] = x.feel; feeling = surface; view?.near(); box.innerHTML = `<p>${text}${quiet()}</p><p>Now rub the picture with your finger or mouse.</p><small>Computer-made sound. Some phones also buzz.</small>`; Senses.stroke(surface); }
  else { const [sound, text, film, credit] = x[k]; box.innerHTML = `<p>${text}${quiet()}</p>${film ? `<video controls muted loop playsinline ${calm ? '' : 'autoplay'} aria-label="${esc(x.gloss)}, moving picture"><source src="media/${film}.webm" type="video/webm"><source src="media/${film}.mp4" type="video/mp4"></video>` : `<img src="media/${x.id}.jpg" alt="${esc(x.gloss)}">`}<small>${credit}</small>`; Senses.sound(sound); }
  box.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
}
function quiz(hinted = false, line = 'Look at the object. Which word is it?') {
  const x = t(); feeling = null; Senses.stop(); view?.far(); let n = 0; for (const c of x.id) n = n * 31 + c.charCodeAt(0) >>> 0;   // the same three words, in a fixed order, each time
  const rest = THINGS.filter(o => o !== x && o.word !== x.word), two = [rest[n % rest.length], rest[(n + 1 + n % 5) % rest.length]], all = [...two]; all.splice(n % 3, 0, x);
  $('card').innerHTML = `<h2>${line}</h2><div class="row">${all.map(o => `<button data-a="${o.id}" lang="${o.lang}">${esc(o.word)}</button>`).join('')}</div><div class="row"><button id="show">Show me</button></div>`;
  document.querySelectorAll('[data-a]').forEach(b => b.onclick = () => { const o = THINGS.find(v => v.id === b.dataset.a); if (o !== x) return quiz(true, `<span lang="${o.lang}">${esc(o.word)}</span> is ${esc(o.gloss)}. Try again.`);
    log.push({ id: x.id, day: new Date().toLocaleDateString('en-CA'), result: hinted ? 'hinted' : 'yes' }); keep();
    $('card').innerHTML = `<h2>${hinted ? 'Yes, with a hint' : 'Yes, from memory'}</h2><div class="word" lang="${x.lang}">${esc(x.word)}</div><p>Say it once more.</p><div class="row"><button class="main" id="next">Next thing</button><button id="again">Look again</button></div>`; $('next').onclick = () => show(now + 1); $('again').onclick = () => show(now); $('next').focus({ preventScroll: true }); });
  $('show').onclick = () => show(now); $('card').querySelector('button').focus({ preventScroll: true });
}
const label = () => { $('mute').textContent = Senses.muted ? 'Sound is off' : 'Sound is on'; }; $('mute').onclick = () => { Senses.muted = !Senses.muted; label(); }; label(); $('leave').onclick = () => Senses.stop();

function scene() {
  const T = THREE, cv = $('view'), r = new T.WebGLRenderer({ canvas: cv, antialias: true, alpha: true }); r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.1;
  const s = new T.Scene(), cam = new T.PerspectiveCamera(34, 1, .05, 50), turn = new T.Group(), load = new T.GLTFLoader(), kept = new Map(), ray = new T.Raycaster(); s.add(turn);
  s.add(new T.HemisphereLight('#fff4e0', '#4a5a66', 2.1)); for (const [c, n, ...p] of [['#ffe7c4', 2.6, 2.5, 4, 3.5], ['#a9ccff', 1.2, -4, 1.5, -2]]) { const l = new T.DirectionalLight(c, n); l.position.set(...p); s.add(l); }
  const plate = new T.Mesh(new T.CircleGeometry(1.5, 48), new T.MeshBasicMaterial({ color: '#34495a' })); plate.rotation.x = -Math.PI / 2; plate.position.y = -.86; s.add(plate);
  const ring = new T.Mesh(new T.RingGeometry(.05, .075, 28), new T.MeshBasicMaterial({ color: '#ffd36b', depthTest: false, transparent: true })); ring.visible = false; ring.renderOrder = 9; s.add(ring);
  function stone() { const g = new T.IcosahedronGeometry(1, 5), p = g.attributes.position, v = new T.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + .10 * Math.sin(v.x * 3.1 + 1) * Math.cos(v.y * 2.7) + .07 * Math.sin(v.z * 5.3 + v.x * 2); p.setXYZ(i, v.x * k * 1.15, v.y * k * .74, v.z * k * .9); } g.computeVertexNormals(); return new T.Mesh(g, Senses.grain(new T.MeshStandardMaterial({ color: '#a59c90', roughness: .95 }), [5, 5, 5], .55, .05, 'grit')); }
  function glass() { const g = new T.Group(), pane = new T.Mesh(new T.CylinderGeometry(.5, .4, 1.3, 40, 1, true), new T.MeshStandardMaterial({ color: '#e6f6ff', transparent: true, opacity: .32, roughness: .05, side: T.DoubleSide, depthWrite: false })), water = new T.Mesh(new T.CylinderGeometry(.455, .385, .9, 40), new T.MeshStandardMaterial({ color: '#6cc4e0', transparent: true, opacity: .8, roughness: .08 })), rim = new T.Mesh(new T.TorusGeometry(.5, .014, 10, 40), new T.MeshStandardMaterial({ color: '#f3fbff', roughness: .1 })); water.position.y = -.18; rim.rotation.x = Math.PI / 2; rim.position.y = .65; g.add(water, pane, rim); return g; }
  async function get(x) { if (kept.has(x.id)) return kept.get(x.id); const o = x.model === '@stone' ? stone() : x.model === '@glass' ? glass() : (await load.loadAsync('../physical/' + x.model)).scene; if (x.tilt) o.rotation.x = x.tilt; if (x.roll) o.rotation.z = x.roll;
    const g = new T.Group(); g.add(o); const b = new T.Box3().setFromObject(g), k = 1.7 / Math.max(...b.getSize(new T.Vector3()).toArray()); o.position.sub(b.getCenter(new T.Vector3())); g.scale.setScalar(k); const w = new T.Group(); w.add(g); kept.set(x.id, w); return w; }
  let yaw = .5, tip = .22, zoom = 1, want = 1, drag = null, touch = new Map(), pinch = 0, token = 0, rubs = 0, idle = 0;
  async function put(x) { const me = ++token; yaw = .5; tip = .22; want = 1; turn.clear(); delete cv.dataset.thing; try { const o = await get(x); if (me !== token) return; turn.add(o); cv.dataset.thing = x.id; cv.hidden = false; $('flat').hidden = true; } catch { if (me === token) flat(x); } }
  const closer = d => { want = Math.max(.42, Math.min(1.35, want * d)); }; $('in').onclick = () => closer(.8); $('out').onclick = () => closer(1.25); cv.addEventListener('wheel', e => { e.preventDefault(); closer(Math.exp(e.deltaY * .0012)); }, { passive: false });
  const hit = e => { const b = cv.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), cam); return ray.intersectObject(turn, true)[0]; };
  const feel = (e, k) => { const h = hit(e); ring.visible = !!h; if (!h) return false; ring.position.copy(h.point); ring.quaternion.copy(cam.quaternion); Senses.rub(feeling, k); rubs++; return true; };
  cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); touch.set(e.pointerId, e); idle = 0; drag = { x: e.clientX, y: e.clientY }; drag.rub = feeling && touch.size === 1 && feel(e, .3); };
  cv.onpointermove = e => { if (!touch.has(e.pointerId)) return; touch.set(e.pointerId, e); if (touch.size === 2) { const [a, b] = [...touch.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (pinch) closer(pinch / d); pinch = d; ring.visible = false; return; }
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; if (drag.rub) return void feel(e, Math.min(1, Math.hypot(dx, dy) / 22)); yaw += dx * .011; tip = Math.max(-.7, Math.min(1.35, tip + dy * .009)); };
  cv.onpointerup = cv.onpointercancel = e => { touch.delete(e.pointerId); pinch = 0; ring.visible = false; const o = [...touch.values()][0]; if (o) drag = { x: o.clientX, y: o.clientY }; };
  cv.onkeydown = e => { const k = e.key; if (k === 'ArrowLeft') yaw -= .2; else if (k === 'ArrowRight') yaw += .2; else if (k === 'ArrowUp') tip = Math.max(-.7, tip - .15); else if (k === 'ArrowDown') tip = Math.min(1.35, tip + .15); else if (k === '+' || k === '=') closer(.85); else if (k === '-') closer(1.18); else if ((k === ' ' || k === 'Enter') && feeling) Senses.stroke(feeling); else return; idle = 0; e.preventDefault(); };
  const size = () => { const b = $('stage').getBoundingClientRect(); r.setSize(b.width, b.height, false); cam.aspect = b.width / b.height; cam.updateProjectionMatrix(); }; new ResizeObserver(size).observe($('stage')); size();
  const wave = $('wave').getContext('2d'), bars = new Array(24).fill(0); let then = performance.now();
  r.setAnimationLoop(q => { const dt = Math.min(.05, (q - then) / 1000); then = q; if (document.hidden) return; idle += dt; if (!calm && !touch.size && !feeling && idle > 1.5) yaw += dt * .25; zoom += (want - zoom) * Math.min(1, dt * 7); turn.rotation.set(0, yaw, 0); const d = 3.55 * zoom * Math.max(1, .95 / cam.aspect); cam.position.set(0, Math.sin(tip) * d, Math.cos(tip) * d); cam.lookAt(0, 0, 0); r.render(s, cam);
    bars.push(Senses.level()); bars.shift(); wave.clearRect(0, 0, 240, 80); if (Math.max(...bars) > .01) { wave.fillStyle = '#ffd36b'; bars.forEach((v, i) => wave.fillRect(i * 10, 40 - v * 36, 6, 4 + v * 72)); } });
  return { put, near: () => { want = .62; }, far: () => { want = 1; }, get rubs() { return rubs; }, get yaw() { return yaw; }, get zoom() { return want; }, info: r.info };
}
function flat(x) { $('view').hidden = true; const i = $('flat'); i.hidden = false; i.alt = x.gloss; i.src = `media/${x.id}.jpg`; if (x.id === 'stone') i.hidden = true; }
try { view = scene(); } catch (e) { console.warn('3D is not available here:', e.message); $('zoom').hidden = true; view = { put: flat, near() {}, far() {} }; }
const first = THINGS.findIndex(x => x.id === location.hash.slice(1)); show(Math.max(0, first), false); self.wordTable = { show, use, get log() { return log; }, get view() { return view; } }; document.body.dataset.ready = 'yes';
}
