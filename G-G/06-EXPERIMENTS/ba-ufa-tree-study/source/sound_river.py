"""The Sound River: һыу -> су -> su. A 12-second silent vertical film (288 frames, 24 fps).

  blender --background --factory-startup --python sound_river.py -- --repo PATH --out PATH
Options after the second "--": --start 1 --end 288 --step 1  --width 720 --samples 16 --save river.blend
--save renders nothing: it writes one self-contained file, with every frame keyed, for a render farm.
Tested with Blender 5.3.1. Reads BashTat-Palace, never writes to it. No network.
Frames that already exist are skipped, so a stopped render can be continued.
The valley is invented. It is not a map of a real river.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector, noise

LANG = {"ba": ("Bashkort", "F2C230"), "tt": ("Tatar", "3FA66B"), "tr": ("Turkish", "D64545")}
IDS = ["ba:һыу", "tt:су", "tr:su"]
FPS, LAST, V = 24, 288, 3.1
GATE = (96, 180)                  # frames when the word changes
WATER = 0.0


def rgb(h):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def ease(a, b, f):
    t = max(0, min(1, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


def river_x(y):
    return 1.6 * math.sin(y * .05) + 9 * ease(45, 130, y) * math.sin((y - 45) * .03)


def word_y(f):                    # steady drift, settling at the end
    return V * (f - 1) / FPS if f < 228 else V * (227 + 30 * (1 - math.exp(-(f - 228) / 30))) / FPS


class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.b = s.n["Principled BSDF"]; s.out = s.n["Material Output"]
    def put(s, k, v): s.b.inputs[k].default_value = v; return s
    def img(s, path, scale, data=False, box=False):
        t = s.n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path), check_existing=True)
        if data: t.image.colorspace_settings.name = "Non-Color"
        c = s.n.new("ShaderNodeTexCoord"); m = s.n.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = (scale,) * 3
        if box: t.projection, t.projection_blend = "BOX", .25
        s.l.new(c.outputs["Object"], m.inputs[0]); s.l.new(m.outputs[0], t.inputs[0]); return t
    def haze(s, far=150, col="D9A58C", near=14):  # cheap evening haze: fade to sky colour with distance
        cam, mr = s.n.new("ShaderNodeCameraData"), s.n.new("ShaderNodeMapRange")
        mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = near, far, .88
        e, mx = s.n.new("ShaderNodeEmission"), s.n.new("ShaderNodeMixShader")
        e.inputs[0].default_value, e.inputs[1].default_value = rgb(col), .8
        s.l.new(cam.outputs["View Distance"], mr.inputs[0]); s.l.new(mr.outputs[0], mx.inputs[0])
        s.l.new(s.b.outputs[0], mx.inputs[1]); s.l.new(e.outputs[0], mx.inputs[2]); s.l.new(mx.outputs[0], s.out.inputs[0])
        return s


def mesh(name, v, f, mats, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    for m in mats: me.materials.append(m)
    if smooth: me.shade_smooth()
    return me


def add(name, data, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o)
    o.location = loc; o.parent = parent; return o


def height(x, y):
    d = abs(x - river_x(y))
    w = 6.2 + 1.1 * noise.noise((y * .09, 3, 0))
    bank = ease(w - 1.2, w + 3.5, d) * 2.1 - .9
    hill = max(0, d - 11) * .30 * (1 + .6 * noise.noise((x * .03, y * .03, 7)))
    return bank + min(hill, 26 + 9 * noise.noise((x * .02, y * .02, 1))) + .35 * noise.noise((x * .25, y * .25, 2)) * ease(w, w + 4, d)


def cone(v, f, z0, r0, z1, r1, n, mi, mats, cx=0, cy=0, jag=0):
    b = len(v)
    for z, r in ((z0, r0), (z1, r1)):
        for i in range(n):
            q = r * (1 + (jag if i % 2 else -jag)) ; a = math.tau * i / n
            v.append((cx + q * math.cos(a), cy + q * math.sin(a), z))
    for i in range(n):
        f.append((b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i)); mats.append(mi)


def trees_kinds(*fog):
    bark = Mat("bark").put("Base Color", rgb("4A3428")).haze(*fog).m
    needle = [Mat(f"needle{i}").put("Base Color", rgb(c)).put("Roughness", .9).haze(*fog).m for i, c in enumerate(("2F4A38", "3A5A3C"))]
    white = Mat("birch").put("Base Color", rgb("E4DDD0")).haze(*fog).m
    leaf = [Mat(f"leaf{i}").put("Base Color", rgb(c)).put("Roughness", .8).haze(*fog).m for i, c in enumerate(("D99A2B", "C97A24"))]
    kinds, r = [], random.Random(4)
    for k in range(3):
        v, f, mi = [], [], []
        cone(v, f, 0, .16, 2, .08, 6, 0, mi)
        for j in range(8):
            z = 1 + j * .78; q = 1.55 * (1 - j / 8.6)
            cone(v, f, z - .28 * r.random(), q * r.uniform(.9, 1.1), z + 1.15, .04, 14, 1, mi, jag=.16)
        me = mesh(f"pine{k}", v, f, [bark, needle[k % 2]]); me.polygons.foreach_set("material_index", mi); kinds.append(me)
    for k in range(3):
        v, f, mi = [], [], []
        cone(v, f, 0, .11, 5.6, .03, 7, 0, mi)
        for _ in range(950):
            a, h = r.uniform(0, math.tau), r.random()
            q = 1.35 * math.sin(math.pi * (h * .86 + .1)) * r.random() ** .45
            c = Vector((q * math.cos(a), q * math.sin(a), 2 + 4.4 * h))
            u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); w = u.orthogonal().normalized(); s = r.uniform(.07, .14)
            b = len(v); v += [c - u * s, c + w * s * .7, c + u * s, c - w * s * .7]; f.append((b, b + 1, b + 2, b + 3)); mi.append(1)
        me = mesh(f"birch{k}", v, f, [white, leaf[k % 2]]); me.polygons.foreach_set("material_index", mi); kinds.append(me)
    return kinds


def trees(tex):
    kinds, r, n = trees_kinds(), random.Random(7), 0
    while n < 900:
        y = r.uniform(-16, 170); side = r.choice((-1, 1)); d = 9.5 + abs(r.gauss(0, 17)); x = river_x(y) + side * d
        if any(abs(y - g) < 2.6 and d < 14 for g in BRIDGES): continue
        pick = r.randrange(3, 6) if r.random() < (.62 if d < 17 else .22) else r.randrange(3)
        o = add("tree", kinds[pick], (x, y, height(x, y) - .15)); s = r.uniform(.7, 1.35); o.scale = (s, s, s * r.uniform(.9, 1.2)); o.rotation_euler.z = r.uniform(0, 6.28); n += 1


def bridge(y, stone, trim):
    """A plain round stone arch over the water."""
    R, W, T, H, half = 5.1, 1.3, 11.5, 7.0, 32
    x0, z0 = river_x(y), -.6
    v, f = [], []
    arc = [(R * math.cos(math.pi * i / half), z0 + 1.1 + R * math.sin(math.pi * i / half)) for i in range(half + 1)]
    inner = [(R, z0)] + arc + [(-R, z0)]
    def top(px): return H - .0045 * px * px * 2
    outer = [(T, z0)] + [(T * math.cos(math.pi * i / half), 0) for i in range(half + 1)] + [(-T, z0)]
    outer = [(px, z0 if i in (0, half + 2) else top(px)) for i, (px, _) in enumerate(outer)]
    m = len(inner)
    for yy in (-W, W):
        v += [(a, yy, b) for a, b in inner] + [(a, yy, b) for a, b in outer]
    for i in range(m - 1):
        a, b, c, d = i, i + 1, m + i + 1, m + i; k = 2 * m
        f += [(a, b, c, d), (k + a, k + d, k + c, k + b), (a, k + a, k + b, b), (d, c, k + c, k + d)]
    add("bridge", mesh("bridge", v, f, [stone]), (x0, y, 0))
    for yy in (-W - .07,):                # ring of cut stones, on the side the camera sees
        v, f = [], []
        for i in range(25):
            a0, a1 = math.pi * (i + .06) / 25, math.pi * (i + .94) / 25; b = len(v)
            for q in (yy - .1, yy + .1):
                for rr, a in ((R + .01, a0), (R + .62, a0), (R + .62, a1), (R + .01, a1)): v.append((rr * math.cos(a), q, z0 + 1.1 + rr * math.sin(a)))
            f += [(b, b+1, b+2, b+3), (b+4, b+7, b+6, b+5), (b, b+4, b+5, b+1), (b+1, b+5, b+6, b+2), (b+2, b+6, b+7, b+3), (b+3, b+7, b+4, b)]
        add("ring", mesh("ring", v, f, [trim]), (x0, y, 0))


def text(s, size, mat, parent=None, loc=(0, 0, 0), depth=0, align="LEFT"):
    c = bpy.data.curves.new(s, "FONT"); c.body, c.size, c.align_x = s, size, align
    c.extrude = depth; c.bevel_depth = depth * .14; c.bevel_resolution = 2; c.materials.append(mat)
    return add(s, c, loc, parent)


def glow(name, col, k=1):
    m = Mat(name); e = m.n.new("ShaderNodeEmission"); e.inputs[0].default_value, e.inputs[1].default_value = rgb(col), k
    m.l.new(e.outputs[0], m.out.inputs[0]); return m.m


def rect(name, x, y, w, h, mat, cam, z):
    o = add(name, mesh(name, [(x, y, 0), (x+w, y, 0), (x+w, y+h, 0), (x, y+h, 0)], [(0, 1, 2, 3)], [mat]), (0, 0, z), cam)
    return o


def flat(o):
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


BRIDGES = [word_y(g) for g in GATE]


def build(repo, width, samples):
    net = {n["id"]: n for n in json.loads((repo / "net/bashtat_net.json").read_text(encoding="utf-8"))["nodes"]}
    words = []
    for i in IDS:
        if i not in net or "water" not in net[i].get("gloss", ""): raise SystemExit(f"{i} is not 'water' in BashTat Net")
        words.append((net[i]["lang"], net[i]["text"]))
    A = repo / "app/vr-expanding-world"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; r = s.render
    r.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 0; s.cycles.caustics_reflective = False
    r.use_persistent_data = True; r.resolution_x, r.resolution_y = width, width * 16 // 9
    r.fps = FPS; s.frame_start, s.frame_end = 1, LAST; r.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .35
    w = s.world = bpy.data.worlds.new("sky"); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    bg = n.get("Background") or n.new("ShaderNodeBackground"); wo = n.get("World Output") or n.new("ShaderNodeOutputWorld"); l.new(bg.outputs[0], wo.inputs[0])
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(A / "sky/dusk.jpg"))
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(SKY)
    l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], e.inputs[0]); l.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.15
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy, sun.angle, sun.color = 3.2, .03, rgb("FFB46B")[:3]
    so = add("sun", sun); so.visible_glossy = False; so.rotation_euler = Vector((-.38, -1, -.23)).to_track_quat("-Z", "Y").to_euler()

    M = A / "mapsynth"
    def textured(name, folder, scale, tint=None, bump=.6):
        m = Mat(name); t = m.img(M / folder / "albedo.jpg", scale, box=True)
        if tint:
            mx = m.n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
            m.l.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = tint; m.l.new(mx.outputs[2], m.b.inputs["Base Color"])
        else: m.l.new(t.outputs[0], m.b.inputs["Base Color"])
        bp = m.n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .06
        m.l.new(t.outputs[0], bp.inputs["Height"]); m.l.new(bp.outputs[0], m.b.inputs["Normal"]); m.put("Roughness", .9); return m
    ground = textured("ground", "forest_floor", .32, (.62, .62, .5, 1)).haze().m
    stone = textured("stone", "old_stone_wall", .3, (1.0, .92, .84, 1), 1).haze().m
    trim = Mat("trim").put("Base Color", rgb("B9A58E")).put("Roughness", .85).haze().m
    xs = [-85 + 170 * i / 190 for i in range(191)]; ys = [-20 + 210 * j / 230 for j in range(231)]
    xs = [x * (.35 + .65 * abs(x) / 85) for x in xs]
    v = [(x + river_x(y), y, height(x + river_x(y), y)) for y in ys for x in xs]; q = len(xs)
    add("valley", mesh("valley", v, [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(len(ys)-1) for i in range(q-1)], [ground], True))
    wm = Mat("water").put("Base Color", rgb("16394A")).put("Roughness", .06).put("IOR", 1.33)
    nz = wm.n.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.5; nz.inputs["Detail"].default_value = 4
    c, m2 = wm.n.new("ShaderNodeTexCoord"), wm.n.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value = (.8, 1.9, 1)
    wm.l.new(c.outputs["Object"], m2.inputs[0]); wm.l.new(m2.outputs[0], nz.inputs["Vector"])
    bp = wm.n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .12
    wm.l.new(nz.outputs[0], bp.inputs["Height"]); wm.l.new(bp.outputs[0], wm.b.inputs["Normal"]); wm.haze(260)
    add("water", mesh("water", [(-60, -25, 0), (60, -25, 0), (60, 200, 0), (-60, 200, 0)], [(0, 1, 2, 3)], [wm.m]))
    trees(M)
    for y in BRIDGES: bridge(y, stone, trim)

    # Words: the first letter wears the language colour, the rest is ivory.
    word = add("word", None); ivory = Mat("ivory").put("Base Color", rgb("FFF4DF")).put("Roughness", .35)
    ivory.b.inputs["Emission Color"].default_value = rgb("FFF0D8"); ivory.put("Emission Strength", .30)
    groups = []
    for lang, t in words:
        g = add(t, None, parent=word); m = Mat(lang).put("Base Color", rgb(LANG[lang][1])).put("Roughness", .3)
        m.b.inputs["Emission Color"].default_value = rgb(LANG[lang][1]); m.put("Emission Strength", .55)
        a, b = text(t[0], 3.3, m.m, g, depth=.22), text(t[1:], 3.3, ivory.m, g, depth=.22)
        bpy.context.view_layer.update(); ax = max(p[0] for p in a.bound_box) + .14; b.location.x = ax - min(p[0] for p in b.bound_box)
        full = b.location.x + max(p[0] for p in b.bound_box); low = min(p[1] for p in a.bound_box)
        for o in (a, b): o.location.x -= full / 2; o.rotation_euler.x = math.pi / 2
        g["w"] = full; groups.append(g)
    cam = add("cam", bpy.data.cameras.new("cam")); s.camera = cam; cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width = 30, "HORIZONTAL", 24
    fill = bpy.data.lights.new("fill", "AREA"); fill.size, fill.energy, fill.color = 5, 420, rgb("FFE2C2")[:3]
    fo = add("fill", fill, (2.5, 2.5, 0), cam); fo.visible_glossy = False

    # Captions sit one metre from the camera: .8 wide, 1.42 tall.
    ink, paper, grey = glow("ink", "1E2A36"), glow("paper", "FBF3E4", 1.9), glow("grey", "6A7480")
    tags = []
    for lang, t in words:
        h = add("tag " + lang, None, parent=cam); parts = [rect("p", -.19, -.545, .38, .085, paper, h, -1.0), rect("c", -.175, -.53, .014, .055, glow(lang + "t", LANG[lang][1]), h, -.999),
            text(LANG[lang][0], .042, ink, h, (-.145, -.516, -.998)), text("water", .03, grey, h, (.172, -.513, -.998), align="RIGHT")]
        [flat(o) for o in parts]; tags.append(h)
    end = add("end", None, parent=cam); parts = [rect("e", -.35, -.66, .70, .40, paper, end, -.99)]
    for i, (lang, t) in enumerate(words):
        y = -.345 - i * .088
        parts += [rect("c", -.325, y - .012, .016, .06, glow(lang + "e", LANG[lang][1]), end, -.989), text(t[0], .078, glow(lang + "f", {"ba": "B98700", "tt": "2B8450", "tr": "C23434"}[lang]), end, (-.285, y, -.988))]
        bpy.context.view_layer.update(); a = parts[-1]
        b = text(t[1:], .078, ink, end, (0, y, -.988)); bpy.context.view_layer.update()
        b.location.x = a.location.x + max(p[0] for p in a.bound_box) + .006 - min(p[0] for p in b.bound_box)
        parts += [b, text(LANG[lang][0], .034, grey, end, (.325, y + .006, -.988), align="RIGHT")]
    parts.append(text("one river, one old word: water", .032, grey, end, (-.285, -.632, -.988)))
    [flat(o) for o in parts]

    def hide(o, h):
        for k in [o, *o.children_recursive]: k.hide_render = h
    def pose(f):
        y = word_y(f); word.location = (river_x(y), y, .16 + .06 * math.sin(f * .11)); word.rotation_euler = (.02 * math.sin(f * .07), .025 * math.sin(f * .09 + 1), 0)
        on = [1 - ease(GATE[0] - 7, GATE[0], f), ease(GATE[0] - 1, GATE[0] + 8, f) * (1 - ease(GATE[1] - 7, GATE[1], f)), ease(GATE[1] - 1, GATE[1] + 8, f)]
        for g, k in zip(groups, on): hide(g, k < .02); g.scale = (max(k, .01),) * 3
        fin = ease(234, 250, f)
        for i, (h, k) in enumerate(zip(tags, on)): hide(h, k < .6 or fin > 0 or f < 10)
        hide(end, fin == 0); end.location.y = -.5 * (1 - fin)
        cy = y - 11.2 + 1.6 * ease(1, 70, f); cx = river_x(cy) + .7 * math.sin(f * .013)
        cam.location = (cx, cy, 2.6 + 1.9 * (1 - ease(1, 80, f)))
        at = Vector((river_x(y), y, 2.05 - 1.3 * fin)); cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
        nz.inputs["W"].default_value = f * .022; m2.inputs["Location"].default_value[1] = -f * .05
    pose.objects = [word, cam, end, *groups, *tags]; pose.water = (nz.inputs["W"], m2.inputs["Location"])
    return pose


def bake(pose, width, samples, path):
    """Save one file that needs no script, no fonts and no outside pictures: for a render farm."""
    s = bpy.context.scene; s.frame_set(1)
    for o in s.objects: o.hide_set(False); o.select_set(False)
    letters = [o for o in s.objects if o.type == "FONT"]
    for o in letters: o.select_set(True)
    bpy.context.view_layer.objects.active = letters[0]; bpy.ops.object.convert(target="MESH")
    shown = {}
    for f in range(1, LAST + 1):
        pose(f)
        for o in pose.objects:
            for k in ("location", "rotation_euler", "scale"): o.keyframe_insert(k, frame=f)
            for c in (o, *o.children_recursive):
                if c in pose.objects[:2]: continue
                if shown.get(c) != c.hide_render: c.keyframe_insert("hide_render", frame=f); shown[c] = c.hide_render
        for w in pose.water: w.keyframe_insert("default_value", frame=f)
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = width, width * 16 // 9, 100
    s.cycles.samples, s.cycles.use_adaptive_sampling, s.cycles.use_animated_seed = samples, True, True
    r.filepath = "//frames/"; s.frame_set(60)
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
    for i in bpy.data.images:
        if i.packed_file: i.filepath = "//" + Path(i.filepath).parent.name + "-" + Path(i.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


SKY = 0


def main():
    global SKY
    a = argparse.ArgumentParser(prog="sound_river.py")
    a.add_argument("--repo", type=Path, default=Path.cwd()); a.add_argument("--out", type=Path, required=True)
    for k, d in (("start", 1), ("end", LAST), ("step", 1), ("width", 720), ("samples", 16), ("sky", -130)): a.add_argument("--" + k, type=int, default=d)
    a.add_argument("--save", type=Path)
    o = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); SKY = o.sky
    repo, out = o.repo.resolve(), o.out.resolve()
    if not (repo / "net/bashtat_net.json").is_file(): raise SystemExit(f"Not the BashTat-Palace folder: {repo}")
    if out == repo or repo in out.parents: raise SystemExit("Choose an --out folder outside the repo.")
    if not bpy.app.background or bpy.data.filepath: raise SystemExit("Use blender --background --factory-startup, never an open scene.")
    out.mkdir(parents=True, exist_ok=True); pose = build(repo, o.width, o.samples); s = bpy.context.scene
    for f in range(o.start, o.end + 1, o.step) if not o.save else ():
        p = out / f"{f:04d}.png"
        if p.is_file() and p.stat().st_size: continue
        s.frame_set(f); pose(f); s.cycles.seed = f
        tmp = out / f"part-{f:04d}.png"; s.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); tmp.replace(p); print("frame", f, flush=True)
    if o.save:
        bake(pose, o.width, o.samples, o.save.resolve()); print("saved", o.save)


if __name__ == "__main__":
    main()
