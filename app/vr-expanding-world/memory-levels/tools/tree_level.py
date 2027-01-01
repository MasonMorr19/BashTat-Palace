"""The Tree on the Ufa Edge: one Blender scene for the lesson page (level.glb) and the four storyboard pictures.

  blender --background --factory-startup --python tree_level.py -- --repo PATH --out PATH [--width 720] [--samples 32] [--only 1,2,3,4] [--no-pictures]
Keep sound_river.py in the same folder. Tested with Blender 5.3.1. Reads BashTat-Palace, never writes to it.
An imagined study path, not a surveyed place. The book in the branches is an invented memory picture.
"""
import argparse, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Matrix, noise
from sound_river import Mat, add, mesh, text, glow, rect, flat, rgb, ease, trees_kinds

FOG = (230, "DDAF92", 22)
TREE = Vector((2.75, 13, 0))
GREEN = "rest"


def tube(path, radii, n=10):
    v, f = [], []; side = Vector((0, 1, 0))
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); a = (side - t * side.dot(t)).normalized(); b = t.cross(a)
        for k in range(n):
            w = math.tau * k / n; r = radii[i] * (1 + .10 * math.sin(3 * w + i * .9)); v.append(p + a * r * math.cos(w) + b * r * math.sin(w))
    for i in range(len(path) - 1):
        for k in range(n): f.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    f.append(tuple(range((len(path)-1)*n, len(path)*n))); return v, f


def curve(pts, n):
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = P[i-1:i+3]; out.append(.5 * ((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return out + [pts[-1]]


def box(name, lo, hi, mat, parent=None, loc=(0, 0, 0)):
    (a, b, c), (d, e, g) = lo, hi
    return add(name, mesh(name, [(a,b,c),(d,b,c),(d,e,c),(a,e,c),(a,b,g),(d,b,g),(d,e,g),(a,e,g)], [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], [mat]), loc, parent)


def edge(y): return 4.9 + .5 * noise.noise((y * .18, 0, 4))           # where the bank drops to the river


def ground_z(x, y):
    hill = max(0, -x - 5) * .16 * (1 + .5 * noise.noise((x * .08, y * .08, 2))); fall = ease(edge(y), edge(y) + 3.2, x) * 8.6
    return hill + .10 * noise.noise((x * .5, y * .5, 9)) * ease(1.5, 3, abs(x)) - fall


def build(repo, film):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = repo / "app/vr-expanding-world"; M = A / "mapsynth"
    def plain(name, col, rough=.85, metal=0):
        m = Mat(name).put("Base Color", rgb(col)).put("Roughness", rough).put("Metallic", metal); return (m.haze(*FOG) if film else m).m
    def skin(name, col, folder, scale, tint, bump=.7):
        if not film: return plain(name, col, .95)
        m = Mat(name); t = m.img(next((M / folder).glob("albedo.*")), scale, box=True); x = m.n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
        m.l.new(t.outputs[0], x.inputs[6]); x.inputs[7].default_value = tint; m.l.new(x.outputs[2], m.b.inputs["Base Color"]); b = m.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05
        m.l.new(t.outputs[0], b.inputs["Height"]); m.l.new(b.outputs[0], m.b.inputs["Normal"]); m.put("Roughness", .9); return m.haze(*FOG).m
    grass = skin("grass", "7C7A3E", "forest_floor", .45, (.72, .74, .5, 1)); dirt = skin("path", "B59B78", "aged_concrete", .35, (1.0, .74, .48, 1)); stone = skin("stone", "8F8578", "old_stone_wall", .55, (1, .93, .86, 1))
    bark = skin("bark", "5B4130", "pine_bark", .9, (.95, .82, .7, 1), 1); wood, rail = plain("wood", "C98F55", .55), plain("rail", "6B4A33", .7); leafs = [plain(f"gold{i}", c, .7) for i, c in enumerate(("E0A22E", "CC7B22", "B9922B"))]
    cover, paper, ivory = plain("cover", "8C2F2B", .5), plain("paper", "FFF6E2", .7), plain("sign", "F6EAD2", .7)

    xs, ys = [-26 + i * .75 for i in range(57)], [-14 + j * 1.0 for j in range(70)]; q = len(xs)
    v = [(x, y, ground_z(x, y)) for y in ys for x in xs]; add("ground", mesh("ground", v, [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(len(ys)-1) for i in range(q-1)], [grass], True))
    pv = [(c * (1.25 + .12 * noise.noise((y * .6, c, 1))) + .25 * math.sin(y * .25), y, .045) for y in [-4 + k * .5 for k in range(69)] for c in (-1, 1)]; add("path", mesh("path", pv, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(68)], [dirt]))
    if film:
        wm = Mat("water").put("Base Color", rgb("1B4354")).put("Roughness", .07); nz = wm.n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .9; c = wm.n.new("ShaderNodeTexCoord"); wm.l.new(c.outputs["Object"], nz.inputs["Vector"])
        b = wm.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .22; b.inputs["Distance"].default_value = .1; wm.l.new(nz.outputs[0], b.inputs["Height"]); wm.l.new(b.outputs[0], wm.b.inputs["Normal"]); water = wm.haze(420, FOG[1]).m
    else: water = plain("water", "2F6C80", .12)
    add("river", mesh("river", [(3, -60, 0), (62, -60, 0), (62, 190, 0), (3, 190, 0)], [(0, 1, 2, 3)], [water]), (0, 0, -8.1))
    far = [(60 + 16 * noise.noise((y * .03, 1, 0)) + k * 9, y, -8.6 + (0, 5, 13, 17)[k] * (1 + .5 * noise.noise((y * .04, k, 3)))) for y in range(-60, 191, 5) for k in range(4)]; n = len(far) // 4
    add("far_bank", mesh("far_bank", far, [(4*j+k, 4*j+k+1, 4*j+k+5, 4*j+k+4) for j in range(n-1) for k in range(3)], [grass], True))

    # A rail keeps the walk away from the edge. It opens only around the trunk.
    for y0, y1 in ((1, 11.4), (14.8, 27)):
        k = round((y1 - y0) / 2.1)
        for i in range(k + 1): box("rail_post", (-.06, -.06, -.3), (.06, .06, 1.05), rail, None, (3.3, y0 + (y1 - y0) * i / k, 0))
        for z in (.5, .98): box("rail_bar", (-.035, 0, -.045), (.035, y1 - y0, .045), rail, None, (3.3, y0, z))
    def post_sign(name, x, y, turn):
        o = add(name, None, (x, y, 0)); o.rotation_euler.z = turn; box(name + "_post", (-.05, -.05, 0), (.05, .05, 1.75), rail, o); box(name + "_board", (-.55, -.05, 1.25), (.55, -.10, 1.75), ivory, o); return o
    for x in (-1.9, 1.9): box("gate_post", (-.11, -.11, 0), (.11, .11, 2.7), rail, None, (x, -.2, 0))
    box("gate_beam", (-2.25, -.13, 2.7), (2.25, .13, 2.95), wood, None, (0, -.2, 0)); post_sign("exit_sign", 1.75, 25.4, .25)
    rnd = random.Random(5)
    def rock(name, x, y, r, mat):
        import bmesh
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=r); [setattr(p, "co", p.co * (1 + .35 * noise.noise(p.co * 1.6 / r + Vector((x, y, 0)))) * Vector((1, .8, .68)).length / 1.45) for p in b.verts]
        me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(mat); return add(name, me, (x, y, ground_z(x, y) + r * .3))
    rock("contrast_stone", -2.7, 14.1, .82, stone)
    for _ in range(26):
        y = rnd.uniform(-3, 40); x = rnd.choice((rnd.uniform(-9, -2.2), rnd.uniform(3.6, 4.7)))
        if (Vector((x, y, 0)) - TREE).length > 1.6 and not (-4.4 < x < -1 and 12 < y < 16): rock("rock", x, y, rnd.uniform(.08, .28), stone)

    # The anchor: a tree leaning over the river, with a book held in a fork at reading height.
    tree = add("anchor_tree", None, TREE)
    trunk = curve([Vector(p) for p in ((-.1, 0, -.3), (-.02, 0, .6), (.12, .02, 1.5), (.55, .05, 2.5), (1.35, .1, 3.7), (2.4, .2, 4.9), (3.5, .3, 5.9))], 5); R = [.46 * (1 - i / len(trunk)) ** .8 + .07 + (.20 if i < 2 else .09 if i < 4 else 0) for i in range(len(trunk))]
    tv, tf = tube(trunk, R, 14); add("anchor_trunk", mesh("anchor_trunk", tv, tf, [bark], True), (0, 0, 0), tree)
    limbs = [((.12, .0, 1.5), (-.35, -.45, 1.95), (-.95, -.62, 2.25), (-1.35, -.55, 2.9), (-1.5, -.35, 3.9)), ((.35, .0, 2.1), (.35, -.55, 2.25), (.25, -.85, 2.75), (.2, -.9, 3.6), (.3, -.8, 4.6)),
             ((.9, .1, 3.1), (.4, .6, 4.1), (-.4, 1.1, 5.0), (-1.1, 1.3, 5.6)), ((1.6, .1, 4.0), (1.9, -.8, 4.9), (2.0, -1.7, 5.5)), ((2.2, .2, 4.7), (2.9, 1.2, 5.3), (3.5, 2.0, 5.6)), ((2.9, .25, 5.4), (2.6, .1, 6.4), (2.2, 0, 7.1)), ((3.4, .3, 5.8), (4.4, .1, 6.0), (5.2, -.3, 5.8))]
    tips = []
    for i, l in enumerate(limbs):
        c = curve([Vector(p) for p in l], 5); a, f = tube(c, [(.15 if i < 2 else .13) * (1 - .82 * k / len(c)) for k in range(len(c))], 8); add("anchor_limb", mesh("limb", a, f, [bark], True), (0, 0, 0), tree); tips.append(c[-1]); tips += [c[-4]] if i > 1 else []
    lv, lf, lm = [], [], []
    for t in tips + [trunk[-1], trunk[-4]]:
        for _ in range(760 if film else 170):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, .75))); p = t + d.normalized() * rnd.random() ** .5 * 1.25
            if p.z < 3.15: continue
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); w = u.orthogonal().normalized(); z = rnd.uniform(.055, .115) * (1 if film else 1.9); b = len(lv); lv += [p - u*z, p + w*z*.6, p + u*z, p - w*z*.6]; lf.append((b, b+1, b+2, b+3)); lm.append(rnd.randrange(3))
    o = add("anchor_leaves", mesh("anchor_leaves", lv, lf, leafs), (0, 0, 0), tree); o.data.polygons.foreach_set("material_index", lm)
    book = add("book", None, (-.52, -.80, 2.52), tree); book.rotation_euler = (math.radians(-9), 0, math.radians(-24))
    W, H = .62, .84
    for sgn in (-1, 1):
        half = add("book_half", None, (0, 0, 0), book); half.rotation_euler.z = math.radians(9) * sgn
        x0, x1 = (0, W) if sgn > 0 else (-W, 0); box("book_cover", (x0 - .02, .05, -H/2 - .03), (x1 + .02, .08, H/2 + .03), cover, half); box("book_pages", (x0, 0, -H/2), (x1, .05, H/2), paper, half)
        pg = mesh("page", [(x0 + .03, -.006, -H/2 + .04), (x1 - .03, -.006, -H/2 + .04), (x1 - .03, -.006, H/2 - .04), (x0 + .03, -.006, H/2 - .04)], [(0, 1, 2, 3)], [plain("page_word" if sgn > 0 else "page_picture", "FFF6E2", .7)]); uv = pg.uv_layers.new(name="UVMap")
        for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = c
        add("page_word" if sgn > 0 else "page_picture", pg, (0, 0, 0), half)
    # A wooden leaf on the trunk: the thing you touch.
    lp = [(0, -.26)] + [(.15 * math.sin(math.pi * t) * (1.25 - .5 * t), -.26 + .55 * t) for t in (.15, .3, .5, .7, .88)] + [(0, .30)]; lp += [(-x, y) for x, y in lp[1:-1]][::-1]; k = len(lp)
    plaque = add("plaque", mesh("plaque", [(x, d, z) for d in (-.03, .03) for x, z in lp], [tuple(range(k)), tuple(range(2*k-1, k-1, -1))] + [(j, (j+1) % k + 0, k + (j+1) % k, k + j) for j in range(k)], [wood]), (-.37, -.30, 1.28), tree); plaque.rotation_euler = (math.radians(4), math.radians(-8), math.radians(-50))

    kinds = trees_kinds(*FOG)
    if not film:
        for m in bpy.data.materials:           # the lesson page lights its own scene, so drop the film haze
            if m.name.startswith(("bark", "needle", "birch", "leaf")) and m.node_tree.nodes.get("Mix Shader"): m.node_tree.links.new(m.node_tree.nodes["Principled BSDF"].outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
        for me in kinds[3:]:                   # fewer leaves for phones
            import bmesh; b = bmesh.new(); b.from_mesh(me); fs = [f for f in b.faces if f.material_index == 1]; bmesh.ops.delete(b, geom=fs[::3] + fs[1::3], context="FACES"); [setattr(vv, "co", vv.co) for vv in b.verts]; b.to_mesh(me); b.free()
    for i in range(150 if film else 46):
        if i % 3 == 2: x, y, z = rnd.uniform(66, 90), rnd.uniform(-20, 170), None; z = -4 + (x - 66) * .5
        else: x, y = rnd.uniform(-25, -5.2), rnd.uniform(-6, 54); z = ground_z(x, y)
        t = add("tree", rnd.choice(kinds), (x, y, z - .15)); k = rnd.uniform(.8, 1.4) * (2 if x > 50 else 1); t.scale = (k, k, k); t.rotation_euler.z = rnd.uniform(0, 6)
    return tree, book


SHOTS = {1: ((-.55, -5.2, 1.75), (1.5, 11, 2.35), 26, "1  Arrive", "Walk the path to the leaning tree."), 2: ((-.9, 7.2, 1.65), (3.3, 13, 2.75), 27, "2  Notice", "A tree holds a book in its branches."),
         3: ((1.10, 9.75, 1.95), (2.28, 12.25, 2.45), 34, "3  Act", "Touch the wooden leaf. The page opens."), 4: ((1.10, 9.75, 1.95), (2.28, 12.25, 2.45), 34, "4  Recall", "The page is blank again. What was the word?")}


def picture(repo, n, word, width, samples, path):
    tree, book = build(repo, True); s = bpy.context.scene; r = s.render; A = repo / "app/vr-expanding-world"
    r.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; r.resolution_x, r.resolution_y = width, width * 16 // 9; r.image_settings.file_format = "PNG"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", "AgX - Medium High Contrast", .5
    w = s.world = bpy.data.worlds.new("sky"); w.use_nodes = True; nd, l = w.node_tree.nodes, w.node_tree.links; bg = nd.get("Background") or nd.new("ShaderNodeBackground"); wo = nd.get("World Output") or nd.new("ShaderNodeOutputWorld"); l.new(bg.outputs[0], wo.inputs[0])
    e = nd.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(A / "sky/dusk.jpg")); tc, mp = nd.new("ShaderNodeTexCoord"), nd.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(-112); l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], e.inputs[0]); l.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.1
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy, sun.angle, sun.color = 3.6, .03, rgb("FFB877")[:3]; o = add("sun", sun); o.visible_glossy = False; o.rotation_euler = Vector((.80, .50, -.42)).to_track_quat("-Z", "Y").to_euler()
    eye, at, lens, title, line = SHOTS[n]; cam = add("cam", bpy.data.cameras.new("cam"), eye); s.camera = cam; cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width, cam.data.clip_start = lens, "HORIZONTAL", 24, .05
    if n == 3:
        pg = next(x for x in s.objects if x.name == "page_word"); t = text(word, .25, glow("ink3", "7A3B12"), pg.parent, (.31, -.012, -.02), 0, "CENTER"); t.rotation_euler.x = math.pi / 2; bpy.context.view_layer.update(); k = .50 / t.dimensions.x; t.scale = (k,) * 3
        icon = pg.parent.parent; h = next(x for x in s.objects if x.name == "page_picture").parent; g = glow("leafink", "B87318"); tr = glow("barkink", "5B4130")
        for a, m in (([(-.34, -.011, -.25), (-.28, -.011, -.25), (-.28, -.011, .02), (-.34, -.011, .02)], tr), ([(-.31 + .17 * math.cos(q) , -.012, .10 + .17 * math.sin(q)) for q in [math.tau * i / 14 for i in range(14)]], g)): add("icon", mesh("icon", a, [tuple(range(len(a)))], [m]), (0, 0, 0), h)
    fw = 24 / lens; ink, paper, grey = glow("ink", "1E2A36"), glow("paperc", "FBF3E4", 1.8), glow("grey", "4F5A65"); y = -fw * 16 / 9 / 2 + .05 * fw; x = -fw / 2 + .05 * fw; u = fw * .9
    parts = [rect("p", x, y, u, .17 * u, paper, cam, -1), text(title, .058 * u, ink, cam, (x + .05 * u, y + .098 * u, -.998)), text(line, .040 * u, grey, cam, (x + .05 * u, y + .038 * u, -.998))]; [flat(q) for q in parts]
    r.filepath = str(path); bpy.ops.render.render(write_still=True)


def still(out):
    """The preview picture: beat 2 without its caption strip."""
    if not (out / "beat-2.png").is_file(): return
    im = bpy.data.images.load(str(out / "beat-2.png")); w, h = im.size; keep = w * 3 // 2; px = list(im.pixels)[(h - keep) * w * 4:]
    top = bpy.data.images.new("still", w, keep); top.pixels = px; top.file_format = "JPEG"; top.filepath_raw = str(out / "still.jpg"); top.save(quality=88); print("made still.jpg", flush=True)


def main():
    a = argparse.ArgumentParser(prog="tree_level.py"); a.add_argument("--repo", type=Path, default=Path.cwd()); a.add_argument("--out", type=Path, required=True); a.add_argument("--width", type=int, default=720); a.add_argument("--samples", type=int, default=32); a.add_argument("--only", default="1,2,3,4"); a.add_argument("--no-pictures", action="store_true")
    o = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); repo, out = o.repo.resolve(), o.out.resolve()
    if out == repo or repo in out.parents: raise SystemExit("Choose an --out folder outside the repo.")
    if not bpy.app.background or bpy.data.filepath: raise SystemExit("Use blender --background --factory-startup, never an open scene.")
    w = next((n for n in json.loads((repo / "net/bashtat_net.json").read_text(encoding="utf-8"))["nodes"] if n["id"] == "ba:ағас"), None)
    if not w or "tree" not in w["gloss"]: raise SystemExit("ba:ағас does not mean tree in BashTat Net. Nothing was guessed.")
    out.mkdir(parents=True, exist_ok=True); build(repo, False); bpy.ops.export_scene.gltf(filepath=str(out / "level.glb"), export_format="GLB", export_apply=True, export_yup=True); print("made level.glb", (out / "level.glb").stat().st_size)
    for n in [] if o.no_pictures else map(int, o.only.split(",")): picture(repo, n, w["text"], o.width, o.samples, out / f"beat-{n}.png"); print("made beat", n, flush=True)
    still(out)


if __name__ == "__main__":
    main()
