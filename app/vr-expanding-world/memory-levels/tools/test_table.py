"""Plays the word table, the two walks' menu and the VR pick-up senses in a real browser.
From app/vr-expanding-world:  python -m http.server 8673 --bind 127.0.0.1     then here:  python test_table.py   Needs: pip install playwright"""
import sys
from playwright.sync_api import sync_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8673/"; res = []
def check(n, v): res.append(bool(v)); print("ok  " if v else "FAIL", n)
with sync_playwright() as p:
    br = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"])
    for name, w, h, touch in (("phone", 390, 800, True), ("laptop", 1280, 760, False)):
        c = br.new_context(viewport=dict(width=w, height=h), has_touch=touch, reduced_motion="no-preference" if touch else "reduce", service_workers="block"); pg = c.new_page(); errs, out = [], []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("request", lambda r: r.url.startswith("http") and not r.url.startswith(BASE) and out.append(r.url)); pg.on("response", lambda r: r.status > 399 and errs.append(r.url))
        pg.goto(BASE + "memory-levels/"); pg.wait_for_load_state("networkidle"); check(f"{name}: the menu shows three pictures", pg.evaluate("[...document.images].filter(i=>i.naturalWidth>0).length") == 3); pg.click("text=The word table"); pg.wait_for_selector("body[data-ready]"); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_selector("body[data-ready]")
        n = pg.evaluate("WORD_TABLE.length"); bad = []
        for i in range(n):
            x = pg.evaluate(f"WORD_TABLE[{i}]"); ready = lambda: pg.wait_for_function(f"document.querySelector('#view').dataset.thing==='{x['id']}'", timeout=40000); ready()
            for k in pg.evaluate("[...document.querySelectorAll('[data-k]')].map(b=>b.dataset.k)"):
                pg.click(f"[data-k={k}]"); pg.wait_for_timeout(160); words = pg.inner_text("#sense")
                if len(words) < 20 or "did not play" in words: bad.append((x["word"], k, words))
                if k in ("feel", "hear", "taste"):
                    heard = False   # the sound must really move, not only "play"; slow software graphics can miss a short rub, so look up to four times
                    for _ in range(4):
                        try: pg.wait_for_function("Senses.peak>.03", timeout=1600, polling=15); heard = True; break
                        except Exception: pg.click(f"[data-k={k}]")
                    if not heard: bad.append((x["word"], k, "silent"))
                if pg.locator("#sense video").count(): pg.wait_for_function("document.querySelector('#sense video').readyState>=2", timeout=20000)
                if pg.locator("#sense img").count(): pg.wait_for_function("document.querySelector('#sense img').naturalWidth>0", timeout=20000)
            for b in range(pg.locator("[data-l]:not(:disabled)").count()):
                pg.locator("[data-l]:not(:disabled)").nth(b).click(); pg.wait_for_timeout(160)
                if "did not play" in pg.inner_text("#sense"): bad.append((x["word"], "other language", b))
            if i == 0:
                pg.click("[data-k=feel]"); pg.wait_for_timeout(700); b = pg.locator("#view").bounding_box(); cx, cy = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2; yaw = pg.evaluate("wordTable.view.yaw")
                pg.mouse.move(cx, cy); pg.mouse.down(); [pg.mouse.move(cx + d % 40, cy + d % 23) for d in range(0, 160, 9)]; pg.mouse.up(); check(f"{name}: rubbing makes a sound and does not turn the object", pg.evaluate("wordTable.view.rubs") > 5 and abs(pg.evaluate("wordTable.view.yaw") - yaw) < .001)
                pg.click("[data-k=word]"); pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 80, cy, steps=5); pg.mouse.up(); check(f"{name}: dragging turns the object", abs(pg.evaluate("wordTable.view.yaw") - yaw) > .3)
                z = pg.evaluate("wordTable.view.zoom"); pg.click("#in"); check(f"{name}: it comes closer", pg.evaluate("wordTable.view.zoom") < z); pg.focus("#view"); yaw = pg.evaluate("wordTable.view.yaw"); pg.keyboard.press("ArrowRight"); check(f"{name}: arrow keys turn it", pg.evaluate("wordTable.view.yaw") > yaw + .1)
                pg.click("#mute"); pg.click("[data-k=feel]"); check(f"{name}: sound off is silent, and the page says so", not pg.evaluate("Senses.playing") and "Sound is off" in pg.inner_text("#sense")); pg.click("#mute")
                check(f"{name}: buttons are at least 44 px and nothing overflows", pg.evaluate("[...document.querySelectorAll('button:not([hidden]),.btn')].every(b=>b.offsetHeight>=44)&&document.documentElement.scrollWidth<=innerWidth"))
            pg.click("#hide")
            if x["word"] in pg.inner_text("#card h2"): bad.append((x["word"], "the question shows the answer"))
            if i == 1: pg.locator(f"[data-a]:not([data-a={x['id']}])").first.click()
            pg.click(f"[data-a={x['id']}]")
            if pg.evaluate("wordTable.log.at(-1).result") != ("hinted" if i == 1 else "yes"): bad.append((x["word"], "result"))
            pg.click("#next")
        check(f"{name}: {n} things, every sense, clip, recording and question works {bad[:3]}", not bad); pg.reload(); pg.wait_for_selector("body[data-ready]"); check(f"{name}: it remembers after a reload", f"{n - 1} remembered" in pg.inner_text("#card"))
        check(f"{name}: no errors and nothing from outside {errs[:2] + out[:2]}", not errs and not out); c.close()
    c = br.new_context(viewport=dict(width=390, height=800), service_workers="block"); pg = c.new_page(); pg.add_init_script("HTMLCanvasElement.prototype.getContext=new Proxy(HTMLCanvasElement.prototype.getContext,{apply:(f,t,a)=>/webgl/.test(a[0])?null:Reflect.apply(f,t,a)})")
    pg.goto(BASE + "memory-levels/things.html#honey"); pg.wait_for_selector("body[data-ready]"); check("no 3D: a picture takes its place", pg.evaluate("!document.querySelector('#flat').hidden") and "бал" in pg.inner_text("#card")); c.close()
    c = br.new_context(viewport=dict(width=1280, height=760), service_workers="block"); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(BASE); pg.wait_for_function("window.WordSenses&&window.StreetWalk?.data", timeout=120000)
    check("palace: the menu has Touch and taste", pg.locator("#quickSenses").count() == 1); known = pg.evaluate("[...PALACE_PHYSICAL_MODELS,...PALACE_WORLD_PROPS].map(m=>m.id)"); check("palace: every object that has a feel is a real object", set(pg.evaluate("Object.keys(WordSenses.OBJECTS)")) <= set(known))
    # A pretend pick-up: a real one needs a headset or a PS4 controller.
    pg.evaluate("""()=>{window.__held=[];const real=window.ExhibitInspection;window.ExhibitInspection=new Proxy(real,{get:(o,k)=>k==='info'?{...o.info,held:window.__held}:o[k]});window.__held=['honey_jar_display']}"""); heard = True
    try: pg.wait_for_function("WordSenses.info.sounds===1&&Senses.playing", timeout=30000)
    except Exception: heard = False
    check("palace: an object in the hand makes its own sound", heard); pg.evaluate("window.__held=[]"); pg.wait_for_function("!WordSenses.info.held.length", timeout=30000); check("palace: putting it back makes it quiet", not pg.evaluate("Senses.playing")); check(f"palace: no page errors {errs[:2]}", not errs)
    for what, button in (("an exhibit", "culture49Senses"), ("a prop", "propSenses")):
        if button == "culture49Senses": pg.evaluate("()=>{const s=document.querySelector('#culture49Select');const o=new Option('x','ufa-food');s.append(o);o.selected=true}")
        else: pg.evaluate("()=>{const s=document.querySelector('#propSelect');const o=new Option('x','teapot');s.append(o);o.selected=true}")
        pg.evaluate(f"document.querySelector('#{button}').click()")
        try: pg.wait_for_function("Senses.peak>.03", timeout=20000); good = True
        except Exception: good = False
        check(f"palace: {what} can be felt and heard with one button, with words on screen", good and "ticky" in pg.evaluate("document.querySelector('#culture49InspectStatus').textContent") if button == "culture49Senses" else good and len(pg.evaluate("document.querySelector('#propsStatus').textContent")) > 10)
    check("palace: the extra words have a voice", pg.evaluate("['ba:самауыр','tr:semaver','tt:читек','ru:чай'].every(k=>SpeechShelf.exact(...k.split(':')))"))
    pg.evaluate("document.querySelector('#quickSenses').click()"); pg.wait_for_url("**/memory-levels/", timeout=30000); check("palace: the button opens the new pages", pg.inner_text("h1") == "Words to touch, hear and taste"); pg.click("text=The Tree on the Ufa Edge"); pg.wait_for_selector("body[data-ready]", timeout=60000); check("the walk opens in 3D", pg.get_attribute("body", "data-ready") == "3d"); pg.click("#leave"); pg.wait_for_url("**/memory-levels/index.html"); check("Leave goes back to the menu", True); br.close()
print(sum(res), "of", len(res)); sys.exit(not all(res))
