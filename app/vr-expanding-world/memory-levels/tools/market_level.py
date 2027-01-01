"""The Water Jar by the Market: one Blender scene for the tubig lesson (level.glb) and its four storyboard pictures.

  blender --background --factory-startup --python market_level.py -- --repo PATH --out PATH [--width 720] [--samples 32] [--only 1,2,3,4] [--no-pictures]
Keep sound_river.py and tree_level.py in the same folder. Tested with Blender 5.3.1. Reads BashTat-Palace, never writes to it.
A made-up market stop with a Bulacan feeling. It is not a real place or a real stall.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, noise
from sound_river import Mat, add, mesh, text, glow, rect, flat, rgb, ease
from tree_level import tube, curve, box, still

FOG = (260, "CFE0E4", 26); WORD = "tubig"; JAR = (2.2, 12.1, .18)


def lathe(name, prof, n, mats, loc=(0, 0, 0), parent=None, pick=None):
    v = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for r, z in prof for i in range(n)]
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    me = mesh(name, v, f, mats, True)
    if pick: me.polygons.foreach_set("material_index", [pick(j) for j in range(len(prof)-1) for _ in range(n)])
    return add(name, me, loc, parent)


def ground_z(x, y): return max(0, abs(x) - 7) * .07 * (1 + .6 * noise.noise((x * .06, y * .06, 2))) + .07 * noise.noise((x * .5, y * .5, 9)) * ease(1.5, 3, abs(x))


def frond_mesh(v, f, mi, base, yaw, rise, L, w, droop, m, seg=8):
    for s in (-1, 1):
        b = len(v)
        for i in range(seg + 1):
            t = i / seg; d = L * t; c = Vector((d * math.cos(yaw) * (1 - .12 * t), d * math.sin(yaw) * (1 - .12 * t), rise * t - droop * t * t)) + base
            k = w * math.sin(math.pi * min(1, t * .9 + .08)) * (1 if i % 2 or w > .4 else .72); side = Vector((-math.sin(yaw), math.cos(yaw), -.45 * s)) * s
            v += [c, c + side * k]
        for i in range(seg): f.append((b + 2*i, b + 2*i + 1, b + 2*i + 3, b + 2*i + 2)); mi.append(m)


def plants(trunk, greens):
    out, r = [], random.Random(8)
    for k in range(3):
        h = (6.2, 7.6, 5.2)[k]; lean = (.9, -1.2, .5)[k]; P = curve([Vector(p) for p in ((0, 0, -.2), (lean * .25, 0, h * .35), (lean * .7, .1, h * .7), (lean, .1, h))], 4)
        v, f = tube(P, [.17 - .07 * i / len(P) for i in range(len(P))], 8); mi = [0] * len(f)
        for i in range(13): frond_mesh(v, f, mi, P[-1], i * 2.4, r.uniform(.5, 1.5), r.uniform(2.3, 3.0), .34, r.uniform(1.6, 2.9), 1)
        me = mesh(f"palm{k}", v, f, [trunk, greens[0]]); me.polygons.foreach_set("material_index", mi); out.append(me)
    v, f, mi = [], [], []
    for i in range(8): frond_mesh(v, f, mi, Vector((0, 0, .5 + .1 * (i % 3))), i * 2.4, r.uniform(1.5, 2.3), r.uniform(1.5, 2.0), .42, r.uniform(1.1, 2.0), 0, 7)
    out.append(mesh("broadleaf", v, f, [greens[1]])); return out


def build(repo, film):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = repo / "app/vr-expanding-world"; M = A / "mapsynth"
    def plain(name, col, rough=.85, metal=0):
        m = Mat(name).put("Base Color", rgb(col)).put("Roughness", rough).put("Metallic", metal); return (m.haze(*FOG) if film else m).m
    def skin(name, col, folder, scale, tint):
        if not film: return plain(name, col, .95)
        m = Mat(name); t = m.img(next((M / folder).glob("albedo.*")), scale, box=True); x = m.n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
        m.l.new(t.outputs[0], x.inputs[6]); x.inputs[7].default_value = tint; m.l.new(x.outputs[2], m.b.inputs["Base Color"]); b = m.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .6; b.inputs["Distance"].default_value = .05
        m.l.new(t.outputs[0], b.inputs["Height"]); m.l.new(b.outputs[0], m.b.inputs["Normal"]); m.put("Roughness", .9); return m.haze(*FOG).m
    grass = skin("grass", "7FA04A", "grass_ground", .5, (.95, 1.75, .62, 1)); dirt = skin("path", "D9BE8E", "aged_concrete", .35, (1.25, 1.0, .68, 1)); bamboo, dark = plain("bamboo", "D2AE62", .55), plain("wood", "8A5A33", .7); trunk = plain("palm_trunk", "8C7558"); greens = [plain("palm_green", "4E8B3C", .6), plain("broad_green", "6DB04A", .5)]
    indigo, ivory, red, gold = plain("indigo", "28508C", .8), plain("ivory", "FFF3DC", .8), plain("red", "CF4436", .8), plain("gold", "F0B93B", .8); blue, band = plain("jar_blue", "1F5FA8", .18), plain("jar_cream", "F3E6C8", .3)
    xs, ys = [-34 + i * 1.0 for i in range(69)], [-14 + j * 1.2 for j in range(66)]; q = len(xs)
    add("ground", mesh("ground", [(x, y, ground_z(x, y)) for y in ys for x in xs], [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(len(ys)-1) for i in range(q-1)], [grass], True))
    pv = [(c * (1.3 + .1 * noise.noise((y * .6, c, 1))) + .25 * math.sin(y * .22), y, .05) for y in [-4 + k * .5 for k in range(69)] for c in (-1, 1)]; add("path", mesh("path", pv, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(68)], [dirt]))
    hills = [(x, 66 + 6 * k, -2 + (0, 7, 15, 20)[k] * (.7 + .6 * noise.noise((x * .035, k * .4, 5)))) for x in range(-110, 111, 6) for k in range(4)]; n = len(hills) // 4
    add("far_bank", mesh("far_bank", hills, [(4*j+k, 4*j+k+4, 4*j+k+5, 4*j+k+1) for j in range(n-1) for k in range(3)], [plain("hill", "7E9E68")], True))

    def pole(a, b, r, mat, parent=None, name="pole"):
        v, f = tube([Vector(a), Vector(b)], [r, r], 8); return add(name, mesh(name, v, f, [mat], True), (0, 0, 0), parent)
    for x in (-1.9, 1.9): pole((x, -.2, -.1), (x, -.2, 3.0), .07, bamboo)
    pole((-2.2, -.2, 2.9), (2.2, -.2, 2.9), .06, bamboo)
    def flags(a, b, k, sag):                # bright bunting
        a, b = Vector(a), Vector(b); P = [a.lerp(b, i / k) - Vector((0, 0, sag * 4 * (i / k) * (1 - i / k))) for i in range(k + 1)]; v, f, mi = [], [], []
        for i in range(k): c = len(v); d = P[i+1] - P[i]; v += [P[i] + d * .08, P[i] + d * .92, P[i] + d * .5 - Vector((0, 0, .26))]; f.append((c, c+1, c+2)); mi.append(i % 4)
        me = mesh("flags", v, f, [red, gold, indigo, ivory]); me.polygons.foreach_set("material_index", mi); add("flags", me); v, f = tube(P, [.008] * len(P), 4); add("string", mesh("string", v, f, [dark]))
    flags((-1.9, -.2, 2.88), (1.9, -.2, 2.88), 12, .28); flags((1.9, -.2, 2.9), (1.6, 9.2, 2.5), 22, .7); flags((-1.9, -.2, 2.9), (-3.1, 15.2, 2.5), 32, .8)

    # The stall and its striped awning.
    for x, h in ((1.75, 2.45), (4.7, 3.0)):
        for y in (9.3, 15.0): pole((x, y, -.1), (x, y, h), .055, bamboo)
    for x, h in ((1.75, 2.42), (4.7, 2.97)): pole((x, 9.1, h), (x, 15.1, h), .045, bamboo)
    k = 15; v, f, mi = [], [], []
    for i in range(k):
        y0, y1 = 9.0 + 6.25 * i / k, 9.0 + 6.25 * (i + 1) / k; c = len(v); v += [(1.3, y0, 2.42), (1.3, y1, 2.42), (5.0, y1, 3.10), (5.0, y0, 3.10), (1.3, y0, 2.22), (1.3, (y0 + y1) / 2, 2.14), (1.3, y1, 2.22)]; f += [(c, c+1, c+2, c+3), (c, c+4, c+5, c+6, c+1)]; mi += [i % 2] * 2
    me = mesh("awning", v, f, [indigo, ivory]); me.polygons.foreach_set("material_index", mi); add("awning", me)
    box("table", (2.75, 12.9, .74), (4.45, 14.7, .80), dark)
    for x in (2.85, 4.35):
        for y in (13.0, 14.6): box("leg", (x - .04, y - .04, 0), (x + .04, y + .04, .74), dark)
    def prop(path, loc, scale, turn):
        before = set(s.objects); bpy.ops.import_scene.gltf(filepath=str(A / "physical" / path)); e = add("prop", None, loc); e.scale = (scale,) * 3; e.rotation_euler.z = turn
        for o in set(s.objects) - before - {e}:
            if o.parent is None: o.parent = e
    prop("models/rice_basket_display.glb", (3.15, 13.5, .80), 1.5, .2); prop("world-props/market_basket.glb", (3.9, 13.35, .80), 1.0, .6); prop("models/philippine_banig.glb", (3.6, 14.2, .815), 1.35, .15); prop("world-props/bread_loaf.glb", (3.55, 14.2, .85), 1.0, .5)

    # The anchor: a blue jar. The word is for the water inside, not for the jar.
    jar = add("anchor_jar", None, JAR)
    for a in range(3): t = math.tau * a / 3; pole((.25 * math.cos(t), .25 * math.sin(t), -.2), (.17 * math.cos(t), .17 * math.sin(t), .02), .03, dark, jar, "jar_stand")
    prof = [(0, .0), (.19, .0), (.27, .10), (.345, .26), (.36, .38), (.34, .50), (.305, .58), (.285, .63), (.30, .68), (.325, .70), (.315, .715), (.285, .70), (.27, .64), (.29, .55)]
    lathe("jar", prof, 40, [blue, band], (0, 0, 0), jar, lambda j: 1 if j in (4, 8, 9) else 0)
    wm = plain("water_blue", "4FB6D8", .06) if not film else None
    if film:
        m = Mat("water_blue").put("Base Color", rgb("2E9CC4")).put("Roughness", .04); wn = m.n.new("ShaderNodeTexWave"); wn.wave_type = "RINGS"; wn.rings_direction = "SPHERICAL"; wn.inputs["Scale"].default_value = 7; wn.inputs["Distortion"].default_value = .6; tc = m.n.new("ShaderNodeTexCoord"); m.l.new(tc.outputs["Object"], wn.inputs["Vector"]); b = m.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .02; m.l.new(wn.outputs[0], b.inputs["Height"]); m.l.new(b.outputs[0], m.b.inputs["Normal"]); wm = m.m
    rings = [(.282 * i / 9, .012 * math.cos(i * 2.1) * (1 - i / 10)) for i in range(10)]; lathe("jar_water", rings, 32, [wm], (0, 0, .625), jar)
    dip = add("dipper", None, (.30, -.12, .74), jar); dip.rotation_euler = (.15, -.35, -.5); lathe("dipper_cup", [(0, 0), (.06, .01), (.085, .05), (.09, .09), (.08, .085), (.05, .03), (0, .02)], 16, [dark], (0, 0, 0), dip); pole((.08, 0, .07), (.36, 0, .15), .012, bamboo, dip)

    # A cloth sign hangs from the awning. It is blank until the water is touched.
    sign = add("sign", None, (2.42, 13.0, 1.72)); sign.rotation_euler.z = math.radians(-33); W, H = .46, .62
    box("sign_cloth", (-W - .04, .0, -H/2 - .04), (W + .04, .02, H/2 + .04), indigo, sign); pole((-W - .1, .01, H/2 + .05), (W + .1, .01, H/2 + .05), .018, bamboo, sign)
    for x in (-.35, .35): pole((x, .01, H/2 + .05), (x, .01, H/2 + .52), .006, dark, sign, "cord")
    for sgn in (-1, 1):
        x0, x1 = (0, W) if sgn > 0 else (-W, 0); nm = "page_word" if sgn > 0 else "page_picture"; pg = mesh(nm, [(x0, -.006, -H/2), (x1, -.006, -H/2), (x1, -.006, H/2), (x0, -.006, H/2)], [(0, 1, 2, 3)], [plain(nm, "FFF6E2", .8)]); uv = pg.uv_layers.new(name="UVMap")
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
        add(nm, pg, (0, 0, 0), sign)

    # The second cue: the same water in a plain glass, across the path.
    box("small_table", (-2.95, 15.6, .76), (-1.95, 16.5, .82), dark)
    for x in (-2.87, -2.03):
        for y in (15.68, 16.42): box("leg", (x - .035, y - .035, 0), (x + .035, y + .035, .76), dark)
    gm = Mat("glass").put("Base Color", rgb("DDF1F5")).put("Roughness", .05).put("Alpha", .28); gm.m.surface_render_method = "BLENDED"; glass = add("drinking_glass", None, (-2.3, 15.95, .82))
    lathe("glass_water", [(0, .015), (.052, .015), (.062, .14), (0, .14)], 24, [wm], (0, 0, 0), glass); lathe("glass_wall", [(0, 0), (.058, 0), (.072, .20), (.068, .20), (.055, .012)], 24, [gm.m], (0, 0, 0), glass)
    for x in (-.1, 1.1): pass
    box("end_post", (1.62, 25.3, 0), (1.72, 25.4, 1.7), dark); box("end_board", (1.15, 25.25, 1.2), (2.2, 25.31, 1.7), ivory)

    kinds = plants(trunk, greens); rnd = random.Random(12)
    for i in range(74 if film else 40):
        y = rnd.uniform(-5, 58); x = rnd.choice((-1, 1)) * rnd.uniform(4.6, 24); near_stall = x > 0 and 9 < y < 17
        if near_stall and x < 7: x += 4
        if x < 0 and 13 < y < 18 and x > -5: x -= 3
        o = add("plant", rnd.choice(kinds[:3] + kinds[3:] * 2), (x, y, ground_z(x, y))); k = rnd.uniform(.8, 1.25); o.scale = (k, k, k); o.rotation_euler.z = rnd.uniform(0, 6)
    return jar, sign


SHOTS = {1: ((-.7, -5.0, 1.7), (1.3, 11, 1.75), 27, "1  Arrive", "Follow the flags to the market stall."), 2: ((-.5, 8.4, 1.65), (2.55, 12.6, 1.35), 29, "2  Notice", "A blue jar stands in the shade."),
         3: ((1.05, 10.5, 1.85), (2.30, 12.5, 1.30), 31, "3  Act", "Touch the water. A wave moves, and the sign fills."), 4: ((1.05, 10.5, 1.85), (2.30, 12.5, 1.30), 31, "4  Recall", "The sign is blank again. What was the word?")}


def picture(repo, n, width, samples, path):
    jar, sign = build(repo, True); s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 2; r.resolution_x, r.resolution_y = width, width * 16 // 9; r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", "AgX - Medium High Contrast", .7
    w = s.world = bpy.data.worlds.new("sky"); w.use_nodes = True; nd, l = w.node_tree.nodes, w.node_tree.links; bg = nd.get("Background") or nd.new("ShaderNodeBackground"); wo = nd.get("World Output") or nd.new("ShaderNodeOutputWorld"); l.new(bg.outputs[0], wo.inputs[0])
    e = nd.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(repo / "app/vr-expanding-world/sky/day.jpg")); l.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.35
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy, sun.angle, sun.color = 4.2, .02, rgb("FFE3B5")[:3]; o = add("sun", sun); o.visible_glossy = False; o.rotation_euler = Vector((.62, .62, -.62)).to_track_quat("-Z", "Y").to_euler()
    eye, at, lens, title, line = SHOTS[n]; cam = add("cam", bpy.data.cameras.new("cam"), eye); s.camera = cam; cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width, cam.data.clip_start = lens, "HORIZONTAL", 24, .05
    if n == 3:
        t = text(WORD, .2, glow("ink3", "1F4E79"), sign, (.23, -.012, -.05), 0, "CENTER"); t.rotation_euler.x = math.pi / 2; bpy.context.view_layer.update(); t.scale = (.38 / t.dimensions.x,) * 3; d = glow("drop", "2E9CC4")
        pts = [(0, .20)] + [(.10 * math.sin(a), -.02 - .10 * math.cos(a) + .0) for a in [math.pi * (.62 - 1.24 * i / 14) for i in range(15)]]; pts = [(-.23 + x, -.012, z) for x, z in pts]; add("icon", mesh("icon", pts, [tuple(range(len(pts)))], [d]), (0, 0, 0), sign)
    fw = 24 / lens; ink, paper, grey = glow("ink", "1E2A36"), glow("paperc", "FBF3E4", 1.8), glow("grey", "4F5A65"); y = -fw * 16 / 9 / 2 + .05 * fw; x = -fw / 2 + .05 * fw; u = fw * .9
    parts = [rect("p", x, y, u, .17 * u, paper, cam, -1), text(title, .058 * u, ink, cam, (x + .05 * u, y + .098 * u, -.998)), text(line, .037 * u, grey, cam, (x + .05 * u, y + .038 * u, -.998))]; [flat(q) for q in parts]
    r.filepath = str(path); bpy.ops.render.render(write_still=True)


def main():
    a = argparse.ArgumentParser(prog="market_level.py"); a.add_argument("--repo", type=Path, default=Path.cwd()); a.add_argument("--out", type=Path, required=True); a.add_argument("--width", type=int, default=720); a.add_argument("--samples", type=int, default=32); a.add_argument("--only", default="1,2,3,4"); a.add_argument("--no-pictures", action="store_true")
    o = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); repo, out = o.repo.resolve(), o.out.resolve()
    if out == repo or repo in out.parents: raise SystemExit("Choose an --out folder outside the repo.")
    if not bpy.app.background or bpy.data.filepath: raise SystemExit("Use blender --background --factory-startup, never an open scene.")
    out.mkdir(parents=True, exist_ok=True); build(repo, False); bpy.ops.export_scene.gltf(filepath=str(out / "level.glb"), export_format="GLB", export_apply=True, export_yup=True); print("made level.glb", (out / "level.glb").stat().st_size)
    for n in [] if o.no_pictures else map(int, o.only.split(",")): picture(repo, n, o.width, o.samples, out / f"beat-{n}.png"); print("made beat", n, flush=True)
    still(out)


if __name__ == "__main__":
    main()
