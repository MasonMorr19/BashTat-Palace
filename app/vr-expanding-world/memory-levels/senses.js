/* Touch, sound and taste helpers for word lessons. No libraries or network. Water and wind are real recordings when Senses.files names them (see media/SOUNDS.md).
   Every other sound is made by the browser, so call it computer-made.
   Senses.sound('wind')  Senses.rub('bark', 0..1)  Senses.say(url)  Senses.stop()  Senses.muted = true   Senses.level() is 0..1, for drawing the sound   Senses.peak is the loudest point of the last half second, for tests */
'use strict';
globalThis.Senses = (() => {
  let ctx = null, out = null, ear = null, noise = null, voice = null, live = new Set(), last = 0, buzzes = 0, muted = false, volume = 1, files = {}; try { muted = localStorage.getItem('blue-atlas:mute') === '1'; } catch {}
  const wave = new Uint8Array(2048);
  const loud = () => muted ? 0 : 1.9 * volume;
  // An iPhone on silent would mute these sounds. This asks it to treat them like a video.
  const speaker = () => { try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} };
  function wake() { speaker();
    if (!ctx) { const A = globalThis.AudioContext || globalThis.webkitAudioContext; if (!A) return null; ctx = new A(); out = ctx.createGain(); const even = ctx.createDynamicsCompressor(); even.threshold.value = -26; even.ratio.value = 5; ear = ctx.createAnalyser(); ear.fftSize = 2048; out.gain.value = loud(); out.connect(even); even.connect(ear); ear.connect(ctx.destination);
      noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    if (ctx.state !== 'running') ctx.resume(); return ctx;
  }
  const hold = n => { live.add(n); n.onended = () => live.delete(n); return n; };
  function hiss(t, dur, freq, q, gain, type = 'bandpass', attack = .004) { const s = hold(ctx.createBufferSource()), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = noise; s.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0004, t + dur); s.connect(f).connect(g).connect(out); s.start(t, Math.random() * 1.5); s.stop(t + dur + .02); return { f, g }; }
  function tone(t, dur, freq, gain, type = 'sine', to = freq, attack = .005) { const o = hold(ctx.createOscillator()), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(freq, t); o.frequency.exponentialRampToValueAtTime(to, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0004, t + dur); o.connect(g).connect(out); o.start(t); o.stop(t + dur + .02); return o; }
  const R = (a, b) => a + Math.random() * (b - a);
  const gust = (t, dur, freq, gain) => { const { f, g } = hiss(t, dur, freq, .6, .0005); g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(.0005, t); g.gain.linearRampToValueAtTime(gain, t + dur * .45); g.gain.linearRampToValueAtTime(.0005, t + dur); f.frequency.linearRampToValueAtTime(freq * 1.7, t + dur * .45); f.frequency.linearRampToValueAtTime(freq * .8, t + dur); };
  // Each sound says how long it lasts, in seconds.
  const SOUNDS = {
    wind: t => { gust(t, 2.6, 420, .30); gust(t + 1.5, 3, 520, .36); for (let i = 0; i < 90; i++) hiss(t + R(.3, 4.2), R(.02, .07), R(3500, 7000), 3, R(.01, .05)); return 4.6; },
    pour: t => { hiss(t, 3.6, 1800, .5, .05, 'bandpass', .25); for (let i = 0; i < 120; i++) { const f = R(380, 1500); tone(t + R(0, 3.3), R(.03, .09), f, R(.02, .10), 'sine', f * R(1.2, 1.9)); } return 3.7; },
    honey: t => { for (let i = 0; i < 7; i++) { const f = R(110, 190); tone(t + .15 + i * .48 + R(0, .15), .26, f, .28, 'sine', f * 1.7, .05); hiss(t + .3 + i * .48, .18, 420, 2, .05, 'bandpass', .05); } return 3.7; },
    crunch: t => { for (let b = 0; b < 4; b++) for (let i = 0; i < 26; i++) hiss(t + b * .55 + R(0, .2), R(.008, .03), R(1400, 5200), 1.6, R(.08, .34) * (1 - b * .15)); return 2.2; },
    crust: t => { for (let i = 0; i < 34; i++) hiss(t + Math.pow(Math.random(), 1.6) * 2.2, R(.006, .02), R(1800, 5200), 2, R(.06, .32)); gust(t + .2, 1.2, 700, .10); return 2.5; },
    simmer: t => { gust(t, 4, 300, .16); gust(t + .3, 3.8, 2600, .05); for (let i = 0; i < 46; i++) { const f = R(160, 420); tone(t + R(.1, 3.7), R(.05, .12), f, R(.03, .09), 'sine', f * 1.5); } return 4.1; },
    flute: t => { const n = [0, 2, 4, 7, 9, 12], tune = [[2, .5], [3, .25], [4, .9], [3, .3], [2, .3], [1, .6], [2, .3], [0, 1.3]]; let at = t; for (const [i, d] of tune) { const f = 523 * 2 ** (n[i] / 12); for (const [m, g] of [[1, .22], [2, .05], [3, .02]]) { const o = tone(at, d + .12, f * m, g, 'sine', f * m, .06), v = hold(ctx.createOscillator()), vg = ctx.createGain(); v.frequency.value = 5.2; vg.gain.value = f * m * .006; v.connect(vg).connect(o.frequency); v.start(at); v.stop(at + d + .14); } hiss(at, d + .1, f * 2, 1.2, .025, 'bandpass', .05); at += d; } return at - t + .2; },
    gongs: t => { const pitch = [220, 262, 294, 349, 392, 440, 523, 587], tune = [0, 2, 4, 2, 5, 4, 2, 0, 1, 3, 5, 7, 5, 3, 1, 0]; tune.forEach((n, i) => { for (const [m, g, d] of [[1, .22, 1.3], [1.52, .08, .8], [2.03, .07, .6], [2.74, .04, .35]]) tone(t + i * .24, d, pitch[n] * m, g, 'sine', pitch[n] * m * .995, .003); hiss(t + i * .24, .03, 1500, 1, .05); }); return 5; },
  };
  // What a fingertip meets: pitch of the grain, its sharpness, loudness, and the buzz pattern for phones and controllers that can shake.
  const SURFACES = { bark: [1000, 1.2, .42, [14, 24, 9, 30, 18]], stone: [2300, 1.1, .26, [8, 14, 8]], weave: [1700, 3, .55, [6, 26, 6, 26, 6, 26]], velvet: [3000, .5, .16, [4]], cloth: [3600, .6, .18, [5]], metal: [3000, 9, .5, [3]], wood: [1300, 2, .36, [8, 34, 8]], crust: [2000, 1.4, .34, [10, 18, 5, 26, 12]], sticky: [520, 1.5, .5, [26]], water: [900, 2, .36, [12, 60, 12]] };
  function buzz(pattern, strength = .5) { let did = false; try { did = !!navigator.vibrate?.(pattern); } catch {} if (did) buzzes++; return did; }
  function rub(kind, strength = .5) { const s = SURFACES[kind]; if (!s) return false; const now = performance.now(); if (now - last < 34) return false; last = now; if (Math.random() < .5) buzz(s[3].slice(0, 1), strength); if (!muted && wake()) { const t = ctx.currentTime, n = kind === 'velvet' || kind === 'cloth' ? 1 : 1 + Math.round(strength * 3); for (let i = 0; i < n; i++) hiss(t + Math.random() * .03, kind === 'velvet' || kind === 'cloth' ? .09 : .02 + Math.random() * .03, s[0] * R(.7, 1.4), s[1], s[2] * (.35 + .65 * strength)); } return true; }
  function stroke(kind) { stop(); buzz(SURFACES[kind]?.[3] || [8]); let n = 0; const id = setInterval(() => { last = 0; rub(kind, .35 + .5 * Math.abs(Math.sin(n / 12 * Math.PI))); if (++n > 24) clearInterval(id); }, 60); strokeId = id; return 1.5; }
  let strokeId = 0;
  function stop() { clearInterval(strokeId); for (const n of live) try { n.stop(); } catch {} live.clear(); if (voice) { voice.pause(); voice = null; } }
  const made = name => SOUNDS[name] && wake() ? SOUNDS[name](ctx.currentTime + .04) : 0;
  // A real recording if this page has one. If the browser cannot play it, the computer-made one steps in.
  function sound(name) { stop(); if (muted) return 0; if (!files[name]) return made(name); const a = player(files[name]); a.play().catch(() => { if (voice === a) { voice = null; made(name); } }); return 4; }
  function player(url) { speaker(); const a = voice = new Audio(url); a.volume = Math.min(1, volume); a.addEventListener('ended', () => { if (voice === a) voice = null; }); return a; }
  function say(url, done) { stop(); if (muted) return Promise.resolve(false); const a = player(url); if (done) a.addEventListener('ended', done); return a.play().then(() => true, () => false); }
  // Gives a plain three.js material real-looking ridges, from its position in space: no picture file and no texture coordinates needed.
  function grain(mat, [x, y, z], dark = .5, bump = .02, kind = 'ridges') { mat.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vGrain;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGrain = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vGrain;
float gH(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float gN(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(gH(i), gH(i + vec3(1,0,0)), f.x), mix(gH(i + vec3(0,1,0)), gH(i + vec3(1,1,0)), f.x), f.y), mix(mix(gH(i + vec3(0,0,1)), gH(i + vec3(1,0,1)), f.x), mix(gH(i + vec3(0,1,1)), gH(i + vec3(1,1,1)), f.x), f.y), f.z); }
float gR(vec3 v) { vec3 p = v * vec3(${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)}); ${kind === 'grit' ? 'return gN(p) * .45 + gN(p * 2.9 + 7.) * .3 + gN(p * 8.3 + 3.) * .25;' : 'float a = abs(gN(p) * 2. - 1.), b = gN(p * 2.7 + 9.); return smoothstep(.0, .42, a) * .7 + b * .3;'} }`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat gV = gR(vGrain); diffuseColor.rgb *= mix(${(1 - dark).toFixed(3)}, 1.18, gV);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition), r1 = cross(dy, normal), r2 = cross(normal, dx); float d = dot(dx, r1); normal = normalize(abs(d) * normal - sign(d) * ${bump.toFixed(4)} * (dFdx(gV) * r1 + dFdy(gV) * r2)); }`); }; mat.customProgramCacheKey = () => 'grain' + [x, y, z, dark, bump, kind]; mat.needsUpdate = true; return mat; }
  function level() { if (!ear || !live.size) return voice && !voice.paused ? .25 + .2 * Math.sin(performance.now() / 60) : 0; ear.getByteTimeDomainData(wave); let m = 0; for (const v of wave) m = Math.max(m, Math.abs(v - 128)); return Math.min(1, m / 60); }
  return { sound, rub, stroke, say, stop, buzz, level, grain, kinds: Object.keys(SOUNDS), surfaces: Object.keys(SURFACES), get muted() { return muted; }, set muted(v) { muted = !!v; if (out) out.gain.value = loud(); if (muted) stop(); try { localStorage.setItem('blue-atlas:mute', muted ? '1' : '0'); } catch {} }, get volume() { return volume; }, set volume(v) { volume = Math.max(0, Math.min(1, +v || 0)); if (out) out.gain.value = loud(); }, get files() { return files; }, set files(v) { files = v; }, get peak() { if (voice) return voice.paused ? 0 : voice.currentTime; if (!ear) return 0; const w = new Uint8Array(ear.fftSize = 32768); ear.getByteTimeDomainData(w); ear.fftSize = 2048; let m = 0; for (const v of w) m = Math.max(m, Math.abs(v - 128)); return m / 128; }, get playing() { return live.size > 0 || !!voice; }, get buzzes() { return buzzes; } };
})();
