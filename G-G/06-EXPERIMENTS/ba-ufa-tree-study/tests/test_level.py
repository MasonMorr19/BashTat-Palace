"""python3 tests/test_level.py   Opens index.html from disk with the network off. Needs: pip install playwright"""
import json, sys, unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parent.parent; shots = Path(sys.argv[1]) if len(sys.argv) > 1 else None; res = []
def check(n, v): res.append([n, bool(v)]); print("ok  " if v else "FAIL", n)
L = json.loads((root / "level-draft.json").read_text(encoding="utf-8")); A = L["anchors"][0]
check("packet: one anchor, exact letters а-ғ-а-с, NFC", len(L["anchors"]) == 1 and [hex(ord(c)) for c in A["surface"]] == ["0x430", "0x493", "0x430", "0x441"] and unicodedata.is_normalized("NFC", A["surface"]))
def tile(pg, c): pg.locator(f'.tiles button:not(:disabled)', has_text=c).first.click()
with sync_playwright() as p:
    br = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for name, w, h, touch in (("phone", 390, 800, True), ("laptop", 1280, 760, False)):
        c = br.new_context(viewport=dict(width=w, height=h), has_touch=touch, offline=True, reduced_motion="no-preference" if touch else "reduce"); pg = c.new_page(); errs, net = [], []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("request", lambda r: r.url.startswith("http") and net.append(r.url))
        snap = lambda n: shots and pg.screenshot(path=shots / f"{name}-{n}.png")
        pg.goto((root / "index.html").as_uri()); pg.wait_for_selector("body[data-ready]", timeout=90000); check(f"{name}: 3D scene opens offline", pg.get_attribute("body", "data-ready") == "3d"); pg.wait_for_timeout(1500); snap(1)
        i = pg.evaluate("({t:level.world.info.render.triangles,c:level.world.info.render.calls})"); print("    ", i)
        check(f"{name}: word is not shown before the leaf is touched", "ағас" not in pg.inner_text("#card"))
        pg.click("#go"); pg.wait_for_selector("#touch", timeout=60000); pg.wait_for_timeout(600); check(f"{name}: reaches the tree", abs(pg.evaluate("level.world.me.z") + 8.2) < .1); snap(2)
        pg.click("#touch"); pg.wait_for_function("level.world.done()", timeout=60000); pg.wait_for_timeout(600); check(f"{name}: reveal shows word and meaning", "ағас" in pg.inner_text("#card") and "tree" in pg.inner_text("#card")); snap(3)
        pg.click("#hide"); pg.wait_for_timeout(1200); check(f"{name}: recall hides the word", "ағас" not in pg.content().split('id="card"')[1].split("</section>")[0]); snap(4)
        order = ''.join(x.strip() for x in pg.locator('.tiles button').all_inner_texts()); check(f"{name}: letter tiles do not give the answer away ({order})", 'ағас' not in order and 'ағ' not in order)
        for x in "агас": tile(pg, x)
        check(f"{name}: г for ғ gets a helpful hint and a retry", "with a bar" in pg.inner_text("#card") and pg.evaluate("level.log.length") == 0)
        for x in "ғас": tile(pg, x)
        check(f"{name}: corrected answer is logged as hinted", pg.evaluate("level.log.at(-1).result") == "hinted")
        pg.click("#next"); pg.click("[data-w=stone]"); check(f"{name}: wrong meaning can be retried", "stone across the path" in pg.inner_text("#card")); pg.wait_for_function("level.world.done()", timeout=60000); pg.wait_for_timeout(500); snap(5)
        pg.click("[data-w=tree]"); check(f"{name}: lesson ends with a next visit", "Come back on" in pg.inner_text("#card")); pg.click("#on"); pg.click("#gate"); check(f"{name}: clean exit to the gate", pg.locator("#go").count() == 1)
        pg.reload(); pg.wait_for_selector("body[data-ready]", timeout=90000); check(f"{name}: next visit asks before showing", "Welcome back" in pg.inner_text("#card")); pg.click("#go"); pg.wait_for_selector(".tiles", timeout=60000)
        pg.keyboard.press("Tab"); [tile(pg, x) for x in "ағас"]; check(f"{name}: unhinted recall is logged as independent", pg.evaluate("level.log.at(-1).result") == "independent" and pg.evaluate("level.log.length") == 2)
        check(f"{name}: due date moves further out", pg.evaluate("level.log.at(-1).next>level.log.at(-1).day"))
        pg.click("#leave"); pg.evaluate("document.querySelector('#view').focus()"); z = pg.evaluate("level.world.me.z"); pg.wait_for_function("level.world.done()", timeout=60000); z = pg.evaluate("level.world.me.z"); pg.keyboard.down("ArrowUp"); pg.wait_for_timeout(1200); pg.keyboard.up("ArrowUp"); check(f"{name}: arrow key walks forward", pg.evaluate("level.world.me.z") < z - .05)
        pg.keyboard.down("d"); pg.wait_for_timeout(2500); pg.keyboard.up("d"); check(f"{name}: path edge holds the walker", pg.evaluate("level.world.me.x") <= 1.451)
        check(f"{name}: buttons are at least 44 px and nothing overflows", pg.evaluate("[...document.querySelectorAll('button')].every(b=>b.offsetHeight>=44)&&document.documentElement.scrollWidth<=innerWidth")); check(f"{name}: no errors, no outside requests {errs[:2] + net[:2]}", not errs and not net); c.close()
    c = br.new_context(viewport=dict(width=390, height=800), offline=True); pg = c.new_page(); pg.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null;Object.defineProperty(window,'localStorage',{get(){throw 1}})"); pg.goto((root / "index.html").as_uri()); pg.wait_for_selector("body[data-ready]", timeout=60000)
    pg.click("#go"); pg.click("#touch"); pg.click("#hide"); [tile(pg, x) for x in "ағас"]; pg.click("#next"); pg.click("[data-w=tree]"); check("no 3D and no storage: the lesson still works as a picture", pg.get_attribute("body", "data-ready") == "still" and "did not let me save" in pg.inner_text("#card")); br.close()
n = sum(v for _, v in res); print(n, "of", len(res)); (root / "evidence").mkdir(exist_ok=True); (root / "evidence/qa.json").write_text(json.dumps(dict(date="2027-01-01", environment="Headless Chrome on Linux, software graphics, simulated phone and laptop sizes", passed=n, total=len(res), checks=res, not_tested=["real phone", "Quest", "PS4 controller", "fluent speaker", "screen reader", "delayed recall by a learner"]), ensure_ascii=False, indent=1), encoding="utf-8"); sys.exit(n != len(res))
