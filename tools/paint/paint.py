"""BashTat paint app: paint pictures for loci stations and pook rooms, in your browser, on your PC.

    python tools/paint/paint.py          # or double-click paint.bat; opens http://127.0.0.1:8766

Two painters (pick one per picture in the page):
  💻 this PC   stabilityai/sd-turbo (already in your Hugging Face cache; offline), on the NVIDIA
               graphics card when there is one, else on the processor (~20-60 s a picture at 512 px). Licence: Stability AI community licence, non-commercial.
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
_painters, _pipes, _lock = {}, {}, threading.RLock()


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


def local_device(torch) -> str:
    """"cuda" when this PC has an NVIDIA card PyTorch can use, else "cpu". BASHTAT_PAINT_DEVICE=cpu|cuda forces one."""
    want = os.environ.get("BASHTAT_PAINT_DEVICE", "").strip().lower()
    if want not in ("", "cpu", "cuda"):
        raise ValueError(f"BASHTAT_PAINT_DEVICE must be cpu or cuda, not {want!r}")
    if want == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("BASHTAT_PAINT_DEVICE=cuda, but PyTorch finds no NVIDIA card on this PC.")
    return want or ("cuda" if torch.cuda.is_available() else "cpu")


def load_local():
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(max(1, min(int(os.environ.get("BASHTAT_PAINT_THREADS", os.cpu_count() or 1)), os.cpu_count() or 1)))
    dev = local_device(torch)
    print(f"Painting on {'the graphics card: ' + torch.cuda.get_device_name(0) if dev == 'cuda' else 'the processor'}")
    pipe = AutoPipelineForText2Image.from_pretrained(LOCAL, torch_dtype=torch.float16 if dev == "cuda" else torch.float32).to(dev)
    pipe.set_progress_bar_config(disable=True)
    _pipes["local"] = pipe

    def make(prompt, negative, seed, steps=1, on_step=None):
        g = torch.Generator("cpu").manual_seed(seed)
        kw = {}
        if on_step and steps > 1:
            def cb(p, i, t, k):
                try:  # decode a small preview of this step so the page can show the picture improving
                    with torch.no_grad():
                        lat = k["latents"] / p.vae.config.scaling_factor
                        im = p.vae.decode(lat).sample[0].clamp(-1, 1).add(1).div(2).permute(1, 2, 0).float().cpu().numpy()
                    from PIL import Image
                    on_step(i + 1, steps, Image.fromarray((im * 255).astype("uint8")))
                except Exception:
                    on_step(i + 1, steps, None)
                return k
            kw = {"callback_on_step_end": cb, "callback_on_step_end_tensor_inputs": ["latents"]}
        return pipe(prompt=prompt, num_inference_steps=steps, guidance_scale=0.0, width=512, height=512,
                    generator=g, **kw).images[0]
    return make


PASSES = 3          # pass 1 paints, passes 2 and 3 redraw it gently
REFINE = 0.34       # how much a pass may change: 0.5 redrew a boy as a telescope, 0.34 kept him
FINAL_SIZE = 768    # the last pass is painted bigger, for finer detail


def load_refiner():
    """Image-to-image with the same sd-turbo weights (shared with load_local, so no second copy in memory)."""
    import torch
    from diffusers import AutoPipelineForImage2Image
    painter("local")
    pipe = AutoPipelineForImage2Image.from_pipe(_pipes["local"])
    pipe.set_progress_bar_config(disable=True)

    def redraw(img, prompt, seed, size):
        from PIL import Image
        img = img.convert("RGB").resize((size, size), Image.LANCZOS)
        g = torch.Generator("cpu").manual_seed(seed)
        return pipe(prompt=prompt, image=img, strength=REFINE, num_inference_steps=3, guidance_scale=0.0,
                    generator=g).images[0]
    return redraw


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

    def make(prompt, negative, seed, steps=1, on_step=None):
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
            _painters[where] = {"online": load_online, "refine": load_refiner}.get(where, load_local)()
        return _painters[where]


_progress: dict = {}  # picture id -> {"step", "steps", "jpg"} while it is being painted


def versions(palace: str, pid: str) -> list[Path]:
    """Every kept copy of a picture, oldest first: <id>.v1.jpg, <id>.v2.jpg, ..."""
    d = pic_dir(palace)
    vs = sorted(d.glob(f"{pid}.v*.jpg"), key=lambda f: int(f.stem.rsplit(".v", 1)[1] or 0)
                if f.stem.rsplit(".v", 1)[1].isdigit() else 0)
    return [f for f in vs if f.stem.rsplit(".v", 1)[1].isdigit()]


def paint(item: dict, prompt: str, where: str, again: bool, style: str, negative: str, steps: int = 1) -> dict:
    """Paint one picture. Every result is kept as <id>.vN.jpg; <id>.jpg is the one the palace shows."""
    import shutil
    pal, pid = item["palace"], item["id"]
    d = pic_dir(pal)
    idx = read_index(pal)
    rec = idx.get(pid, {})
    hist = rec.get("versions", [])
    if not versions(pal, pid) and (d / f"{pid}.jpg").is_file():  # keep a picture made before versions
        shutil.copyfile(d / f"{pid}.jpg", d / f"{pid}.v1.jpg")
        hist = [{k: rec[k] for k in ("prompt", "seed", "painter", "made") if k in rec} | {"v": 1}]
    reroll = rec.get("reroll", 0) + (1 if again else 0)
    t0 = time.time()

    def on_step(i, n, img):
        jpg = None
        if img is not None:
            import io
            b = io.BytesIO()
            img.convert("RGB").save(b, "JPEG", quality=80)
            jpg = b.getvalue()
        _progress[pid] = {"step": i, "steps": n, "jpg": jpg}

    _progress[pid] = {"step": 0, "steps": steps, "jpg": None}
    try:
        try:
            img = painter(where)(f"{style}. {prompt}", negative, item["seed"] + reroll, steps, on_step)
        except TypeError:  # a painter that takes only (prompt, negative, seed)
            img = painter(where)(f"{style}. {prompt}", negative, item["seed"] + reroll)
    finally:
        _progress.pop(pid, None)
    v = max([x.get("v", 0) for x in hist] + [len(versions(pal, pid))]) + 1
    img.convert("RGB").save(d / f"{pid}.v{v}.jpg", quality=88)
    shutil.copyfile(d / f"{pid}.v{v}.jpg", d / f"{pid}.jpg")
    made = {"prompt": prompt, "seed": item["seed"] + reroll, "painter": ONLINE if where == "online" else LOCAL,
            "made": time.strftime("%Y-%m-%d %H:%M"), "steps": steps}
    idx[pid] = made | {"reroll": reroll, "title": item["title"], "seconds": round(time.time() - t0),
                       "shown": v, "versions": hist + [made | {"v": v}]}
    write_index(pal, idx)
    return idx[pid]


def refine(item: dict, style: str) -> dict:
    """Passes 2 and 3: redraw the picture the palace shows, gently, twice. Each pass is kept as a new version."""
    import shutil
    from PIL import Image
    pal, pid = item["palace"], item["id"]
    d = pic_dir(pal)
    idx = read_index(pal)
    rec = dict(idx.get(pid, {}))
    prompt = rec.get("prompt", item["prompt"])
    hist = list(rec.get("versions", []))
    if not versions(pal, pid):  # keep a picture made before versions
        shutil.copyfile(d / f"{pid}.jpg", d / f"{pid}.v1.jpg")
        hist = [{k: rec[k] for k in ("prompt", "seed", "painter", "made") if k in rec} | {"v": 1}]
    v = max([x.get("v", 0) for x in hist] + [int(f.stem.rsplit(".v", 1)[1]) for f in versions(pal, pid)])
    with Image.open(d / f"{pid}.jpg") as f:  # closed before we overwrite it (Windows locks open files)
        img = f.convert("RGB")
    seed = rec.get("seed", item["seed"])
    t0 = time.time()
    for n in range(2, PASSES + 1):
        img = painter("refine")(img, f"{style}. {prompt}", seed + n - 1, FINAL_SIZE if n == PASSES else 512)
        v += 1
        img.convert("RGB").save(d / f"{pid}.v{v}.jpg", quality=88)
        hist.append({"prompt": prompt, "seed": seed + n - 1, "painter": LOCAL, "pass": n,
                     "made": time.strftime("%Y-%m-%d %H:%M"), "v": v})
    shutil.copyfile(d / f"{pid}.v{v}.jpg", d / f"{pid}.jpg")
    idx = read_index(pal)
    idx[pid] = rec | {"title": item["title"], "prompt": prompt, "seed": seed, "shown": v, "passes": PASSES,
                      "refine_seconds": round(time.time() - t0), "versions": hist}
    write_index(pal, idx)
    return idx[pid]


def choose(item: dict, v: int) -> dict:
    """Show kept copy v in the palace (copies it to <id>.jpg)."""
    import shutil
    d = pic_dir(item["palace"])
    f = d / f"{item['id']}.v{v}.jpg"
    if not f.is_file():
        raise FileNotFoundError(f"no version {v}")
    shutil.copyfile(f, d / f"{item['id']}.jpg")
    idx = read_index(item["palace"])
    idx.setdefault(item["id"], {"title": item["title"]})["shown"] = v
    write_index(item["palace"], idx)
    return idx[item["id"]]


def page(data: dict) -> str:
    rows = []
    for it in data["items"]:
        rec = read_index(it["palace"]).get(it["id"], {})
        has = (pic_dir(it["palace"]) / f"{it['id']}.jpg").is_file()
        now = int(time.time())
        img = (f'<img class="main" src="/pic/{it["palace"]}/{it["id"]}.jpg?{now}">' if has
               else '<div class="empty main">no picture yet</div>')
        vs = versions(it["palace"], it["id"])
        shown = rec.get("shown", len(vs))
        strip = "".join(
            f'<img class="v{" on" if int(f.stem.rsplit(".v", 1)[1]) == shown else ""}" data-v="{f.stem.rsplit(".v", 1)[1]}" '
            f'title="version {f.stem.rsplit(".v", 1)[1]}: click to show this one in the palace" '
            f'src="/pic/{it["palace"]}/{f.name}?{now}">' for f in vs)
        rows.append(f'''<div class="card" data-p="{it['palace']}" data-k="{it['kind']}" id="{it['id']}">{img}
<div class="strip">{strip}</div>
<b>{html.escape(it['title'])}</b><span class="meta">{it['palace']} · {it['kind']} · {len(vs) or (1 if has else 0)} version(s)</span>
<textarea>{html.escape(rec.get('prompt', it['prompt']))}</textarea>
<div><button data-go="laptop">💻 Paint</button> <button data-go="online">☁️ Paint online</button>
<button data-go="again">🔁 Again</button> <span class="st"></span></div></div>''')
    return f"""<!doctype html><meta charset="utf-8"><title>BashTat paint</title>
<style>body{{font:16px system-ui;margin:1em auto;max-width:min(96vw,1900px);background:#faf6ee}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}}
.card{{background:#fff;border-radius:12px;padding:10px;box-shadow:0 1px 4px #0002;display:flex;flex-direction:column;gap:6px}}
.card.hl{{outline:4px solid #d4a017}}
.main{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#eee;display:grid;place-items:center;color:#999}}
.strip{{display:flex;gap:4px;overflow-x:auto}}.strip img{{width:52px;height:52px;border-radius:6px;cursor:pointer;opacity:.75;flex:none}}
.strip img.on{{outline:3px solid #8b1e3f;opacity:1}}
textarea{{width:100%;height:4.5em;font:14px system-ui}}.meta{{color:#777;font-size:13px}}button,select{{border-radius:20px;border:1px solid #bbb;padding:4px 10px;background:#fff;cursor:pointer}}
.bar button.on{{background:#8b1e3f;color:#fff}}</style>
<h1>🎨 BashTat paint</h1><p>Edit a prompt, then paint it on this PC (offline) or online (FLUX, better, uses your free
Hugging Face minutes). <b>Again</b> paints the same prompt with a new seed. Every picture is <b>kept</b>: click a small
picture to show that version in the palace (the walk can rotate through all of them). Style added to every prompt:
<i>{html.escape(data['style'])}</i></p>
<div class="bar">Show: <button data-f="all" class="on">All</button> <button data-f="bashkir">Bashkir</button>
<button data-f="tatar">Tatar</button> <button data-f="turkish">Turkish</button> <button data-f="russian">Nature walk</button> · <button data-f="station">Stations</button>
<button data-f="pook">Pook rooms</button> <button data-f="empty">Not painted</button> ·
Steps on this PC: <select id="steps"><option value="1">1 (fast)</option><option value="2">2</option>
<option value="4" selected>4 (watch it improve)</option></select></div><br>
<div class="grid">{''.join(rows)}</div>
<script>
let last='laptop';
function hl(){{const c=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));
 if(c){{c.classList.add('hl');c.scrollIntoView({{block:'center'}})}}}}
hl(); addEventListener('hashchange',hl);
async function post(u,b){{return (await fetch(u,{{method:'POST',body:JSON.stringify(b)}})).json()}}
document.addEventListener('click',async e=>{{
 const f=e.target.dataset.f; if(f){{document.querySelectorAll('.bar button').forEach(b=>b.classList.toggle('on',b===e.target));
  document.querySelectorAll('.card').forEach(c=>c.style.display=(f==='all'||c.dataset.p===f||c.dataset.k===f||(f==='empty'&&c.querySelector('.empty')))?'':'none');return}}
 if(e.target.dataset.v){{const c=e.target.closest('.card'); const j=await post('/choose',{{id:c.id,v:+e.target.dataset.v}});
  if(j.error)return; c.querySelectorAll('.strip img').forEach(i=>i.classList.toggle('on',i===e.target));
  c.querySelector('.main').outerHTML='<img class="main" src="'+e.target.src.split('?')[0].replace(/\\.v\\d+\\.jpg$/,'.jpg')+'?'+Date.now()+'">';return}}
 const go=e.target.dataset.go; if(!go)return; const c=e.target.closest('.card'), st=c.querySelector('.st');
 const where=go==='again'?last:go; if(go!=='again')last=go;
 st.textContent='painting…'; const t0=Date.now();
 const poll=setInterval(async()=>{{const p=await (await fetch('/progress?id='+c.id)).json(); if(!p.steps)return;
  st.textContent='step '+p.step+' of '+p.steps+' · '+Math.round((Date.now()-t0)/1000)+' s';
  if(p.jpg){{c.querySelector('.main').outerHTML='<img class="main" src="/progress.jpg?id='+c.id+'&'+Date.now()+'">'}}}},1000);
 const j=await post('/paint',{{id:c.id,prompt:c.querySelector('textarea').value,where,again:go==='again',steps:+document.getElementById('steps').value}});
 clearInterval(poll);
 if(j.error){{st.textContent='⚠️ '+j.error;return}}
 st.textContent='done in '+Math.round((Date.now()-t0)/1000)+' s · version '+j.shown;
 c.querySelector('.main').outerHTML='<img class="main" src="/pic/'+c.dataset.p+'/'+c.id+'.jpg?'+Date.now()+'">';
 const t=document.createElement('img'); t.className='v on'; t.dataset.v=j.shown; t.title='version '+j.shown;
 t.src='/pic/'+c.dataset.p+'/'+c.id+'.v'+j.shown+'.jpg?'+Date.now();
 c.querySelectorAll('.strip img').forEach(i=>i.classList.remove('on')); c.querySelector('.strip').append(t);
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
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        pid = (q.get("id") or [""])[0]
        if path == "/progress":
            p = _progress.get(pid, {})
            return self.send(200, json.dumps({"step": p.get("step", 0), "steps": p.get("steps", 0),
                                              "jpg": bool(p.get("jpg"))}), "application/json")
        if path == "/progress.jpg" and _progress.get(pid, {}).get("jpg"):
            return self.send(200, _progress[pid]["jpg"], "image/jpeg")
        parts = path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "pic" and parts[1] in {"bashkir", "tatar", "turkish", "russian"}:
            f = pic_dir(parts[1]) / Path(parts[2]).name
            if f.is_file():
                return self.send(200, f.read_bytes(), "image/jpeg")
        self.send(404, "not found", "text/plain")

    def do_POST(self):
        if self.path not in ("/paint", "/choose"):
            return self.send(404, "not found", "text/plain")
        data = json.loads(PROMPTS.read_text(encoding="utf-8"))
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        item = next((i for i in data["items"] if i["id"] == req.get("id")), None)
        if not item:
            return self.send(404, json.dumps({"error": "unknown picture"}), "application/json")
        try:
            if self.path == "/choose":
                return self.send(200, json.dumps(choose(item, int(req.get("v", 0))), ensure_ascii=False),
                                 "application/json")
            steps = int(req.get("steps") or 1)
            rec = paint(item, req.get("prompt") or item["prompt"], req.get("where", "laptop"),
                        bool(req.get("again")), data["style"], data["negative"],
                        steps if steps in (1, 2, 4) and req.get("where") != "online" else 1)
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
