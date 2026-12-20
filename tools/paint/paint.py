"""BashTat paint app: paint pictures for loci stations and pook rooms, in your browser, on your PC.

    python tools/paint/paint.py          # or double-click paint.bat; opens http://127.0.0.1:8766

Two painters (pick one per picture in the page):
  💻 this PC   stabilityai/sd-turbo on the processor (already in your Hugging Face cache; ~20-60 s
               a picture at 512 px; offline). Licence: Stability AI community licence, non-commercial.
  ☁️ online    black-forest-labs/FLUX.1-schnell, the official Space on Hugging Face ZeroGPU, with YOUR
               Hugging Face login (free accounts get a few GPU minutes a day). Much better pictures
               (Apache-2.0 model), needs the internet; the prompt is sent to that Space.

Prompts: app/data/paint/prompts.json (tools/paint/make_prompts.py). Edit a prompt in the page before
painting; your edit is kept in palaces/<palace>/pictures/index.json. "Again" paints the same prompt
with the next seed. Pictures: palaces/<palace>/pictures/<id>.jpg (local; not on GitHub unless you
ask). Only this PC can open the page (127.0.0.1).
"""
from __future__ import annotations

import html
import json
import os
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "app" / "data" / "paint" / "prompts.json"
PORT = 8766
LOCAL = "stabilityai/sd-turbo"
ONLINE = "black-forest-labs/FLUX.1-schnell"
_painters, _lock = {}, threading.Lock()


def pic_dir(palace: str) -> Path:
    d = ROOT / "palaces" / palace / "pictures"
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_index(palace: str) -> dict:
    f = pic_dir(palace) / "index.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def write_index(palace: str, idx: dict):
    (pic_dir(palace) / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1, sort_keys=True),
                                                encoding="utf-8")


def load_local():
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    pipe = AutoPipelineForText2Image.from_pretrained(LOCAL, torch_dtype=torch.float32).to("cpu")
    pipe.set_progress_bar_config(disable=True)

    def make(prompt, negative, seed):
        g = torch.Generator("cpu").manual_seed(seed)
        return pipe(prompt=prompt, num_inference_steps=1, guidance_scale=0.0, width=512, height=512,
                    generator=g).images[0]
    return make


def load_online():
    from gradio_client import Client
    from huggingface_hub import get_token
    tok = get_token()
    if not tok:
        raise RuntimeError("No Hugging Face login on this PC: run  hf auth login  once.")
    try:
        client = Client(ONLINE, hf_token=tok, verbose=False)
    except TypeError:
        client = Client(ONLINE, token=tok, verbose=False)

    def make(prompt, negative, seed):
        try:
            res = client.predict(prompt, seed, False, 768, 768, 4, api_name="/infer")
        except Exception as e:
            if "quota" in str(e).lower():
                raise RuntimeError("Today's free Hugging Face GPU minutes are used up: paint on this PC, "
                                   "or try again tomorrow.") from e
            raise
        path = res[0] if isinstance(res, (list, tuple)) else res
        if isinstance(path, dict):
            path = path.get("path") or path.get("url")
        from PIL import Image
        return Image.open(path)
    return make


def painter(where: str):
    with _lock:
        if where not in _painters:
            _painters[where] = load_online() if where == "online" else load_local()
        return _painters[where]


def paint(item: dict, prompt: str, where: str, again: bool, style: str, negative: str) -> dict:
    idx = read_index(item["palace"])
    rec = idx.get(item["id"], {})
    reroll = rec.get("reroll", 0) + (1 if again else 0)
    t0 = time.time()
    img = painter(where)(f"{style}. {prompt}", negative, item["seed"] + reroll)
    img.convert("RGB").save(pic_dir(item["palace"]) / f"{item['id']}.jpg", quality=88)
    idx[item["id"]] = {"prompt": prompt, "seed": item["seed"] + reroll, "reroll": reroll,
                       "painter": ONLINE if where == "online" else LOCAL, "title": item["title"],
                       "made": time.strftime("%Y-%m-%d %H:%M"), "seconds": round(time.time() - t0)}
    write_index(item["palace"], idx)
    return idx[item["id"]]


def page(data: dict) -> str:
    rows = []
    for it in data["items"]:
        rec = read_index(it["palace"]).get(it["id"], {})
        has = (pic_dir(it["palace"]) / f"{it['id']}.jpg").is_file()
        img = (f'<img src="/pic/{it["palace"]}/{it["id"]}.jpg?{int(time.time())}">' if has
               else '<div class="empty">no picture yet</div>')
        rows.append(f'''<div class="card" data-p="{it['palace']}" data-k="{it['kind']}" id="{it['id']}">{img}
<b>{html.escape(it['title'])}</b><span class="meta">{it['palace']} · {it['kind']}</span>
<textarea>{html.escape(rec.get('prompt', it['prompt']))}</textarea>
<div><button data-go="laptop">💻 Paint</button> <button data-go="online">☁️ Paint online</button>
<button data-go="again">🔁 Again</button> <span class="st"></span></div></div>''')
    return f"""<!doctype html><meta charset="utf-8"><title>BashTat paint</title>
<style>body{{font:16px system-ui;margin:1em auto;max-width:min(96vw,1900px);background:#faf6ee}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}}
.card{{background:#fff;border-radius:12px;padding:10px;box-shadow:0 1px 4px #0002;display:flex;flex-direction:column;gap:6px}}
.card img,.empty{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#eee;display:grid;place-items:center;color:#999}}
textarea{{width:100%;height:4.5em;font:14px system-ui}}.meta{{color:#777;font-size:13px}}button{{border-radius:20px;border:1px solid #bbb;padding:4px 10px;background:#fff;cursor:pointer}}
.bar button.on{{background:#8b1e3f;color:#fff}}</style>
<h1>🎨 BashTat paint</h1><p>Edit a prompt, then paint it on this PC (offline, ~20-60 s) or online (FLUX, better, uses your free
Hugging Face minutes). <b>Again</b> paints the same prompt with a new seed. Style added to every prompt: <i>{html.escape(data['style'])}</i></p>
<div class="bar">Show: <button data-f="all" class="on">All</button> <button data-f="bashkir">Bashkir</button>
<button data-f="tatar">Tatar</button> <button data-f="turkish">Turkish</button> · <button data-f="station">Stations</button>
<button data-f="pook">Pook rooms</button> <button data-f="empty">Not painted</button></div><br>
<div class="grid">{''.join(rows)}</div>
<script>
let last='laptop';
document.addEventListener('click',async e=>{{
 const f=e.target.dataset.f; if(f){{document.querySelectorAll('.bar button').forEach(b=>b.classList.toggle('on',b===e.target));
  document.querySelectorAll('.card').forEach(c=>c.style.display=(f==='all'||c.dataset.p===f||c.dataset.k===f||(f==='empty'&&c.querySelector('.empty')))?'':'none');return}}
 const go=e.target.dataset.go; if(!go)return; const c=e.target.closest('.card'), st=c.querySelector('.st');
 const where=go==='again'?last:go; if(go!=='again')last=go;
 st.textContent='painting…'; const t0=Date.now();
 const r=await fetch('/paint',{{method:'POST',body:JSON.stringify({{id:c.id,prompt:c.querySelector('textarea').value,where,again:go==='again'}})}});
 const j=await r.json(); if(j.error){{st.textContent='⚠️ '+j.error;return}}
 st.textContent='done in '+Math.round((Date.now()-t0)/1000)+' s';
 const img=document.createElement('img'); img.src='/pic/'+c.dataset.p+'/'+c.id+'.jpg?'+Date.now(); c.firstElementChild.replaceWith(img);
}});
</script>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        data = json.loads(PROMPTS.read_text(encoding="utf-8"))
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            return self.send(200, page(data), "text/html; charset=utf-8")
        parts = path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "pic" and parts[1] in {"bashkir", "tatar", "turkish"}:
            f = pic_dir(parts[1]) / Path(parts[2]).name
            if f.is_file():
                return self.send(200, f.read_bytes(), "image/jpeg")
        self.send(404, "not found", "text/plain")

    def do_POST(self):
        if self.path != "/paint":
            return self.send(404, "not found", "text/plain")
        data = json.loads(PROMPTS.read_text(encoding="utf-8"))
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        item = next((i for i in data["items"] if i["id"] == req.get("id")), None)
        if not item:
            return self.send(404, json.dumps({"error": "unknown picture"}), "application/json")
        try:
            rec = paint(item, req.get("prompt") or item["prompt"], req.get("where", "laptop"),
                        bool(req.get("again")), data["style"], data["negative"])
            self.send(200, json.dumps(rec, ensure_ascii=False), "application/json")
        except Exception as e:
            self.send(200, json.dumps({"error": str(e)[:300]}), "application/json")


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"BashTat paint is open at {url}  (close this window to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
