"""python3 test_level.py LEVEL-FOLDER [SCREENSHOT-FOLDER]   Plays any built level from disk with the network off. Needs: pip install playwright"""
import json, sys, unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(sys.argv[1]).resolve(); shots = Path(sys.argv[2]) if len(sys.argv) > 2 else None; res = []
def check(n, v): res.append([n, bool(v)]); print("ok  " if v else "FAIL", n)
L = json.loads((root / "level-draft.json").read_text(encoding="utf-8")); A, S = L["anchors"][0], L["lesson"]; W, M = A["surface"], A["target_sense"]; pool = [*W, *S["extra"]]; G = S["scene"]["spots"]
check("packet: one anchor, normal Unicode, pending speaker check", len(L["anchors"]) == 1 and unicodedata.is_normalized("NFC", W) and L["gates"]["linguistic"] == "pending")
check("letter tiles do not give the answer away", W[:3] not in "".join(pool[i] for i in S["order"]))
slip = next(iter(S["slips"]), None)
def tile(pg, c): pg.locator(".tiles button:not(:disabled)").filter(has_text=c).first.click()
def shown(pg): return W in pg.inner_text("#card")
with sync_playwright() as p:
    br = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for name, w, h, touch in (("phone", 390, 800, True), ("laptop", 1280, 760, False)):
        c = br.new_context(viewport=dict(width=w, height=h), has_touch=touch, offline=True, reduced_motion="no-preference" if touch else "reduce"); pg = c.new_page(); errs, net = [], []
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text)); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("request", lambda r: r.url.startswith("http") and net.append(r.url))
        snap = lambda n: shots and pg.screenshot(path=shots / f"{name}-{n}.png"); still = lambda: pg.wait_for_function("level.world.done()", timeout=60000)
        pg.goto((root / "index.html").as_uri()); pg.wait_for_selector("body[data-ready]", timeout=90000); check(f"{name}: 3D scene opens offline", pg.get_attribute("body", "data-ready") == "3d"); pg.wait_for_timeout(1500); snap(1)
        print("    ", pg.evaluate("({triangles:level.world.info.render.triangles,draws:level.world.info.render.calls})")); check(f"{name}: word is hidden at the start", not shown(pg))
        pg.click("#go"); pg.wait_for_selector("#touch", timeout=60000); pg.wait_for_timeout(600); check(f"{name}: reaches the anchor", abs(pg.evaluate("level.world.me.z") - G["near"][1]) < .1); snap(2)
        pg.click("#touch"); still(); pg.wait_for_timeout(900); check(f"{name}: reveal shows word and meaning", shown(pg) and M in pg.inner_text("#card")); snap(3)
        if S.get("inspect"):
            pg.click("#inspect"); still(); pg.wait_for_timeout(400); ok = True
            for i, x in enumerate(S["inspect"]["senses"]):
                pg.click(f"[data-s='{i}']"); pg.wait_for_timeout(350); words = pg.inner_text("#sense"); ok &= len(words) > 30 and pg.get_attribute(f"[data-s='{i}']", "aria-pressed") == "true"
                if x.get("sound") or x.get("surface"): pg.wait_for_function("Senses.peak>.03", timeout=6000)
                if x.get("audio"): ok &= "did not play" not in words
                if x.get("video"): pg.wait_for_function("document.querySelector('#sense video').readyState>=2", timeout=20000); snap(7)
                if x.get("surface"):
                    yaw = pg.evaluate("level.world.me.yaw"); cx, cy = w * .5, h * (.27 if touch else .5); pg.mouse.move(cx, cy); pg.mouse.down(); [pg.mouse.move(cx + d % 30, cy + d % 17) for d in range(0, 120, 9)]; pg.wait_for_timeout(150); snap(6); pg.mouse.up()
                    check(f"{name}: a finger rubs the object and does not turn your head", pg.evaluate("level.world.rubs") > 3 and abs(pg.evaluate("level.world.me.yaw") - yaw) < .001)
            check(f"{name}: every sense has words, and its sound, recording or clip plays", ok)
            pg.click("#mute"); pg.click(f"[data-s='{len(S['inspect']['senses']) - 2}']"); check(f"{name}: sound can be turned off", not pg.evaluate("Senses.playing")); pg.click("#mute")
            pg.click("#done"); still(); check(f"{name}: back to the word, and silent", shown(pg) and not pg.evaluate("Senses.playing"))
        pg.click("#hide"); pg.wait_for_timeout(1200); check(f"{name}: recall hides the word" , not shown(pg)); snap(4)
        if slip: i = W.index(slip[0]); [tile(pg, x) for x in W[:i]]; tile(pg, slip[1]); [tile(pg, x) for x in [*W[i+1:]]]; check(f"{name}: a common slip gets a helpful hint", S["slips"][slip] in pg.inner_text("#card") and pg.evaluate("level.log.length") == 0); rest = W[i:]
        else: [tile(pg, x) for x in W[:-1]]; tile(pg, S["extra"][0]); rest = W[-1:]
        [tile(pg, x) for x in rest]; check(f"{name}: corrected answer is logged as hinted", pg.evaluate("level.log.at(-1).result") == "hinted"); pg.click("#next")
        for m in S["meanings"]:
            if m != M: pg.click(f"[data-w='{m}']"); check(f"{name}: '{m}' can be retried", S["wrong"][m][0] in pg.inner_text("#card")); still()
        pg.click(f"[data-w='{M}']"); still(); pg.wait_for_timeout(500); check(f"{name}: lesson ends with a next visit", "Come back on" in pg.inner_text("#card")); snap(5)
        pg.click("#on"); pg.click("#gate"); check(f"{name}: clean exit to the gate", pg.locator("#go").count() == 1)
        pg.reload(); pg.wait_for_selector("body[data-ready]", timeout=90000); check(f"{name}: next visit asks before showing", "Welcome back" in pg.inner_text("#card") and not shown(pg)); pg.click("#go"); pg.wait_for_selector(".tiles", timeout=60000)
        pg.click("#show"); check(f"{name}: 'Show me' is logged as missed", pg.evaluate("level.log.at(-1).result") == "missed"); pg.click("#next"); [tile(pg, x) for x in W]; check(f"{name}: unhinted recall is logged as independent, with a later date", pg.evaluate("level.log.at(-1).result=='independent'&&level.log.at(-1).next>level.log.at(-1).day"))
        pg.click("#leave"); still(); pg.evaluate("document.querySelector('#view').focus()"); z = pg.evaluate("level.world.me.z"); pg.keyboard.down("ArrowUp"); pg.wait_for_timeout(1200); pg.keyboard.up("ArrowUp"); check(f"{name}: arrow key walks forward", pg.evaluate("level.world.me.z") < z - .05)
        pg.keyboard.down("d"); pg.wait_for_timeout(2500); pg.keyboard.up("d"); check(f"{name}: path edge holds the walker", pg.evaluate("level.world.me.x") <= S["scene"]["bounds"][1] + .001)
        check(f"{name}: buttons are at least 44 px and nothing overflows", pg.evaluate("[...document.querySelectorAll('button')].every(b=>b.offsetHeight>=44)&&document.documentElement.scrollWidth<=innerWidth")); check(f"{name}: no errors, no outside requests {errs[:2] + net[:2]}", not errs and not net); c.close()
    c = br.new_context(viewport=dict(width=390, height=800), offline=True); pg = c.new_page(); pg.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null;Object.defineProperty(window,'localStorage',{get(){throw 1}})"); pg.goto((root / "index.html").as_uri()); pg.wait_for_selector("body[data-ready]", timeout=60000)
    pg.click("#go"); pg.click("#touch"); pg.click("#hide"); [tile(pg, x) for x in W]; pg.click("#next"); pg.click(f"[data-w='{M}']"); check("no 3D and no storage: the lesson still works as a picture", pg.get_attribute("body", "data-ready") == "still" and "did not let me save" in pg.inner_text("#card")); br.close()
n = sum(v for _, v in res); print(n, "of", len(res)); (root / "evidence").mkdir(exist_ok=True); (root / "evidence/qa.json").write_text(json.dumps(dict(level=L["level_id"], environment="Headless Chrome on Linux, software graphics, simulated phone and laptop sizes", passed=n, total=len(res), checks=res, not_tested=["real phone", "Quest", "PS4 controller", "fluent speaker", "screen reader", "delayed recall by a learner"]), ensure_ascii=False, indent=1), encoding="utf-8"); sys.exit(n != len(res))
