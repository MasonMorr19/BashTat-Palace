"""Share-tab audio source: caption the sound of a browser tab (YouTube, a TV stream page...).

Windows can refuse to let programs record the speakers (some drivers block loopback).
This side-steps it: a small page on http://127.0.0.1:8770 asks Chrome or Edge to share a
tab *with its audio*, turns the sound into 16 kHz mono and posts it here every half
second. Nothing is downloaded or saved from the video; the sound only passes through
memory to the captioner. Captions come back to the same page under the player, and to
the caption window as usual.

Only the Python standard library: http.server on the loopback address, no extra installs.
"""
from __future__ import annotations

import json
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

HOST = "127.0.0.1"
PORT = 8770
MAX_POST = 16000 * 4 * 10  # at most 10 s of float32 audio per post

PAGE = """<!doctype html>
<meta charset="utf-8"><title>BashTat · tab captions</title>
<style>
body{font:20px system-ui,sans-serif;max-width:1000px;margin:1.5em auto;padding:0 1em;background:#0b1d33;color:#eef}
button{font:inherit;padding:.5em 1.1em;border-radius:10px;border:0;background:#13a05a;color:#fff;cursor:pointer}
button.stop{background:#b3412b}
#status{margin:.8em 0;color:#9cf}
#caps{margin-top:1em}
.c{font-size:30px;margin:.25em 0;line-height:1.35}
.c small{font-size:16px;opacity:.7;margin-right:.5em}
.ba{color:#7fe08a}.tt{color:#ffd166}.ru{color:#9cc9ff}
.err{color:#ff8a80}
ol{line-height:1.6}
</style>
<h1>BashTat · tab captions</h1>
<ol>
<li>Open the video (YouTube or a TV stream) in another tab of <b>Chrome or Edge</b>.</li>
<li>Press <b>Share a tab</b>, choose that tab, and leave <b>"Also share tab audio"</b> ticked.</li>
<li>Play the video. Captions appear here and in the caption window.</li>
</ol>
<button id="go">Share a tab</button> <button id="stop" class="stop" hidden>Stop</button>
<div id="status">Not sharing yet.</div>
<div id="caps"></div>
<script>
const SR = 16000;
let ctx, stream, node, buf = [], timer, seen = 0;
const $ = id => document.getElementById(id);
function say(t, err){ $('status').textContent = t; $('status').className = err ? 'err' : ''; }

function down(input, rate){            // average to 16 kHz (rate is 44.1 or 48 kHz)
  const ratio = rate / SR, n = Math.floor(input.length / ratio), out = new Float32Array(n);
  for (let i = 0; i < n; i++){
    const a = Math.floor(i * ratio), b = Math.min(input.length, Math.floor((i + 1) * ratio));
    let s = 0; for (let j = a; j < b; j++) s += input[j]; out[i] = s / Math.max(1, b - a);
  }
  return out;
}

async function send(){
  if (!buf.length) return;
  const n = buf.reduce((k, a) => k + a.length, 0), all = new Float32Array(n);
  let o = 0; for (const a of buf){ all.set(a, o); o += a.length; } buf = [];
  try { await fetch('/audio', {method: 'POST', body: all.buffer}); }
  catch (e) { say('The captioner stopped (is live_subs.py still running?)', true); stop(); }
}

async function poll(){
  try {
    const r = await (await fetch('/captions?since=' + seen)).json();
    for (const c of r.captions){
      const d = document.createElement('div'); d.className = 'c ' + c.lang;
      d.innerHTML = '<small>' + c.label + '</small>'; d.append(c.text);
      $('caps').prepend(d);
    }
    seen = r.next;
    while ($('caps').children.length > 12) $('caps').lastChild.remove();
    if (r.error) say(r.error, true);
  } catch (e) {}
}
setInterval(poll, 700);

async function go(){
  try {
    stream = await navigator.mediaDevices.getDisplayMedia({video: true, audio: true});
  } catch (e) { say('Sharing was cancelled.', true); return; }
  const tracks = stream.getAudioTracks();
  if (!tracks.length){
    say('That share has no sound: share a browser TAB and keep "Also share tab audio" ticked.', true);
    stream.getTracks().forEach(t => t.stop()); return;
  }
  stream.getVideoTracks().forEach(t => t.stop());   // only the sound is needed
  tracks[0].onended = stop;
  ctx = new AudioContext();
  const src = ctx.createMediaStreamSource(new MediaStream(tracks));
  node = ctx.createScriptProcessor(4096, 1, 1);
  let last = 0;   // sent from the audio event too: browsers slow a hidden page's timers to one a minute
  node.onaudioprocess = e => {
    buf.push(down(e.inputBuffer.getChannelData(0), ctx.sampleRate));
    if (performance.now() - last > 500) { last = performance.now(); send(); }
  };
  const mute = ctx.createGain(); mute.gain.value = 0;  // keep the node running, add no echo
  src.connect(node); node.connect(mute); mute.connect(ctx.destination);
  timer = setInterval(send, 500);
  $('go').hidden = true; $('stop').hidden = false;
  say('Sharing the tab\\'s sound. Play the video.');
}

function stop(){
  clearInterval(timer);
  if (stream) stream.getTracks().forEach(t => t.stop());
  if (ctx) ctx.close();
  stream = ctx = null; buf = [];
  $('go').hidden = false; $('stop').hidden = true;
  say('Stopped. Press Share a tab to start again.');
}
$('go').onclick = go; $('stop').onclick = stop;
</script>
"""


class TabSource:
    """Serves the page, receives tab audio, hands it to the captioner, keeps captions for the page."""

    def __init__(self, host: str = HOST, port: int = PORT):
        self.blocks: queue.Queue = queue.Queue(maxsize=200)
        self.captions: list[dict] = []
        self.error: str | None = None
        self.lock = threading.Lock()
        self.server = ThreadingHTTPServer((host, port), self._handler())
        self.server.daemon_threads = True
        port = self.server.server_address[1]
        self.url = f"http://{host}:{port}/"
        self.origins = {f"http://{host}:{port}", f"http://localhost:{port}"}

    def _handler(self):
        src = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):  # quiet console
                pass

            def _send(self, code: int, body: bytes, ctype: str):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path in ("/", "/index.html"):
                    self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
                elif self.path.startswith("/captions"):
                    try:
                        since = int(self.path.split("since=")[1]) if "since=" in self.path else 0
                    except ValueError:
                        since = 0
                    with src.lock:
                        new = src.captions[since:]
                        body = {"captions": new, "next": len(src.captions), "error": src.error}
                    self._send(200, json.dumps(body, ensure_ascii=False).encode("utf-8"), "application/json")
                else:
                    self._send(404, b"not found", "text/plain")

            def do_POST(self):
                if self.path != "/audio":
                    return self._send(404, b"not found", "text/plain")
                # only the page itself may post sound (a different site can't feed the captioner)
                origin = (self.headers.get("Origin") or "").rstrip("/")
                if origin and origin not in src.origins:
                    return self._send(403, b"wrong origin", "text/plain")
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > MAX_POST or n % 4:
                    return self._send(400, b"bad audio", "text/plain")
                block = np.frombuffer(self.rfile.read(n), dtype="<f4").astype(np.float32)
                if src.blocks.full():  # captioner behind: drop the oldest, stay live
                    try:
                        src.blocks.get_nowait()
                    except queue.Empty:
                        pass
                src.blocks.put(block)
                self._send(204, b"", "text/plain")

        return H

    def start(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    def add_caption(self, lang: str, label: str, text: str):
        with self.lock:
            self.captions.append({"lang": lang, "label": label, "text": text})

    def fail(self, message: str):
        with self.lock:
            self.error = message

    def blocks_iter(self):
        """Audio blocks for run_live: waits for the page to send sound."""
        while True:
            yield self.blocks.get()
