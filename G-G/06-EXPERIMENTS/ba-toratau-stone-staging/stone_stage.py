"""The Stone below Toratau, staging only: plain shapes, camera marks and four beats. No final textures, sound or lesson page yet.

  blender --background --factory-startup --python stone_stage.py -- --repo PATH-TO-BashTat-Palace --out PATH [--width 720] [--samples 24] [--only 0,1,2,3,4]
Picture 0 is the plan from above. Tested with Blender 5.3.1. An imagined path, not a map. The hill and the stone come from one function, so they always match.
"""
import argparse, json, math, random, sys
from pathlib import Path
ARGS = argparse.ArgumentParser(prog="stone_stage.py"); ARGS.add_argument("--repo", type=Path, default=Path.cwd()); ARGS.add_argument("--out", type=Path, required=True); ARGS.add_argument("--width", type=int, default=720); ARGS.add_argument("--samples", type=int, default=24); ARGS.add_argument("--only", default="0,1,2,3,4")
OPT = ARGS.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); REPO, OUT = OPT.repo.resolve(), OPT.out.resolve()
sys.path.insert(0, str(REPO / "app/vr-expanding-world/memory-levels/tools"))
import bpy
from mathutils import Vector, noise
from sound_river import Mat, add, mesh, text, glow, rect, flat, rgb, ease
from tree_level import box

EYE = 1.62
STONE = Vector((1.70, 15.0, .76))                       # where the stone rests, on a flat boulder beside the path
LINE = Vector((.287, .958, 0))                           # gate side -> stone -> hill: the learner stands on this line
HILL, FAR = Vector((57, 200, -1.5)), 111                 # 1 km of hill seen from about 1.8 km, drawn nearer and smaller
MARKS = {"gate": (0, -4.6), "near": (0, 9.3), "close": (1.10, 13.0), "last": (-.55, 17.2), "end": (.1, 22.6)}
PARTS = {"word": "таш", "net_id": "ba:таш"}


def shape(u, v):
    """Height 0..1 of the hill over a unit oval. u runs along it, v across. Even slopes, no cliffs, a summit a little off centre, loose stone at the foot."""
    d = math.hypot((u + .10) / (1.10 if u > -.10 else .90), v); a = math.atan2(v, u)
    d *= 1 + .05 * math.sin(3 * a + .6) + .03 * math.sin(7 * a); cone = max(0, 1 - d) ** 1.08
    shoulder = .10 * math.exp(-((u - .42) ** 2 / .03 + (v + .05) ** 2 / .12)); return max(0, cone + shoulder * (1 - min(1, d)) * 2) * .98 + .012 * noise.noise((u * 5, v * 5, 3)) * (d < 1)


def hill_mesh(name, mats, n, wide, deep, tall, bottom=False):
    m = n * 2; pts = [(-.05 * wide, 0, tall * shape(-.10, 0))]
    for i in range(1, n + 1):
        t = i / n; c = -.10 * (1 - t)                    # rings open from the summit to the foot, so the outline is smooth
        for k in range(m): a = math.tau * k / m; u, v = c + t * math.cos(a), t * math.sin(a); pts.append((u * wide / 2, v * deep / 2, tall * shape(u, v) * (1 - t ** 8)))
    f = [(0, 1 + k, 1 + (k+1) % m) for k in range(m)] + [(1 + i*m + k, 1 + (i+1)*m + k, 1 + (i+1)*m + (k+1) % m, 1 + i*m + (k+1) % m) for i in range(n-1) for k in range(m)]
    if bottom: q = len(pts); pts += [(x, y, -.05) for x, y, _ in pts[-m:]]; f += [(q-m+k, q+k, q+(k+1) % m, q-m+(k+1) % m) for k in range(m)] + [tuple(range(q+m-1, q-1, -1))]
    me = mesh(name, pts, f, mats, True)
    if len(mats) > 1:                                    # pale loose stone in patches, more of it low down; grass between
        for g in me.polygons: c = g.center / wide; g.material_index = 1 if noise.noise((c.x * 13, c.y * 13, 5)) + .5 * noise.noise((c.x * 34, c.y * 34, 2)) + .34 * (1 - g.center.z / tall) > .36 else 0
    return me


def ground_z(x, y): return .10 * noise.noise((x * .3, y * .3, 9)) * ease(1.5, 3, abs(x)) + .5 * noise.noise((x * .05, y * .05, 2)) * ease(6, 20, abs(x - .5)) - 1.5 * ease(40, 100, y)


def build(lifted=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); rnd = random.Random(7)
    def plain(name, col, rough=.9): return Mat(name).put("Base Color", rgb(col)).put("Roughness", rough).m
    grass, far_grass, path, chalk, rock, wood, slab, pine = (plain(*a) for a in (("grass", "9AA35F"), ("hill_grass", "8C9D6B"), ("path", "D8C4A0"), ("limestone", "CFC8B8"), ("boulder", "A79F92"), ("wood", "9C8467"), ("slab", "F3EBDA"), ("pine", "5F7A55")))
    xs, ys = [-70, -45, -28, -18, -12, -8, -5.5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5.5, 8, 12, 18, 28, 45, 75, 120, 170], [-16 + 1.5 * i for i in range(36)] + [42, 52, 66, 84, 106, 134, 170, 215, 262]; q = len(xs)
    add("ground", mesh("ground", [(x, y, ground_z(x, y)) for y in ys for x in xs], [(j*q+i, j*q+i+1, (j+1)*q+i+1, (j+1)*q+i) for j in range(len(ys)-1) for i in range(q-1)], [grass], True))
    pv = [(c * (1.25 + .10 * noise.noise((y * .6, c, 1))) + .2 * math.sin(y * .25), y, .05) for y in [-6 + k * .5 for k in range(70)] for c in (-1, 1)]; add("path", mesh("path", pv, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(69)], [path]))
    add("hill", hill_mesh("hill", [far_grass, chalk], 56, FAR, FAR * .85, 28), HILL)
    # The anchor: a flat boulder and the stone that rests on it.
    anchor = add("anchor_stone", None, (STONE.x, STONE.y, 0)); anchor.rotation_euler.z = -math.atan2(LINE.x, LINE.y)
    top = [(.80 * (1 + .10 * math.sin(3 * a) + .05 * math.cos(5 * a)) * math.cos(a), .56 * (1 + .08 * math.sin(2 * a + 1)) * math.sin(a)) for a in (math.tau * i / 18 for i in range(18))]; k = len(top); rings = [(1.20, -.2), (1.16, STONE.z * .3), (1.08, STONE.z * .75), (1.0, STONE.z * .94), (.93, STONE.z)]
    add("boulder", mesh("boulder", [(x * r, y * r, z) for r, z in rings for x, y in top], [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(len(rings)-1) for i in range(k)] + [tuple(range((len(rings)-1)*k, len(rings)*k))], [rock]), (0, 0, 0), anchor)
    lid = add("stone", None, (0, 0, STONE.z + .05), anchor); add("stone_body", hill_mesh("stone_body", [chalk], 14, .94, .80, .237, True), (0, 0, 0), lid)
    for name, x0, x1 in (("page_picture", -.33, 0), ("page_word", 0, .33)):       # two pale panels on the flat underside; they read upright when the stone is turned
        me = mesh(name, [(x0, .17, -.054), (x1, .17, -.054), (x1, -.19, -.054), (x0, -.19, -.054)], [(0, 1, 2, 3)], [plain(name, "FFF6E2", .7)]); uv = me.uv_layers.new(name="UVMap"); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; add(name, me, (0, 0, 0), lid)
    if lifted: lid.location = (0, .10, STONE.z + .385); lid.rotation_euler.x = math.radians(-106)   # turned up on its edge, underside to the learner
    for x in (-2.3, 2.3): box("gate_post", (-.09, -.09, 0), (.09, .09, 3.0), wood, None, (x, -.2, 0))
    box("gate_beam", (-2.6, -.10, 3.0), (2.6, .10, 3.18), wood, None, (0, -.2, 0)); e = add("exit_sign", None, (-1.85, 25.4, 0)); e.rotation_euler.z = -.25; box("exit_sign_post", (-.05, -.05, 0), (.05, .05, 1.7), wood, e); box("exit_sign_board", (-.55, -.05, 1.2), (.55, -.10, 1.7), slab, e)
    cone = mesh("pine", [(math.cos(math.tau * i / 7) * r, math.sin(math.tau * i / 7) * r, z) for r, z in ((.09, 0), (.09, .8), (1.0, .8), (.10, 4.2)) for i in range(7)], [(j*7+i, j*7+(i+1) % 7, (j+1)*7+(i+1) % 7, (j+1)*7+i) for j in range(3) for i in range(7)], [pine])
    def tree(name, x, y, s): o = add(name, cone, (x, y, ground_z(x, y) - .1)); o.scale = (s,) * 3
    tree("contrast_pine", -3.6, 20.2, .95)
    for _ in range(34):                                  # pines frame the view and never stand in front of the hill
        y = rnd.uniform(-8, 70); x = rnd.choice((-1, 1)) * rnd.uniform(7, 14 + y * .5) + (y > 0) * y * .26
        if abs(math.degrees(math.atan2(x - 0, y + 4.6)) - 15.6) > 21 or y < 2: tree("pine", x, y, rnd.uniform(.9, 1.7))
    for _ in range(22):
        y, x = rnd.uniform(-3, 34), rnd.choice((rnd.uniform(-7, -2.1), rnd.uniform(3.2, 7))); r = rnd.uniform(.10, .30); add("rock", hill_mesh("rock", [chalk], 6, r * 2.4, r * 2, r * .9), (x, y, ground_z(x, y) - .02)).rotation_euler.z = rnd.uniform(0, 6)
    return anchor, lid


def light(strength=1.0):
    s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; r.image_settings.file_format = "PNG"; s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", "AgX - Medium High Contrast", .35
    w = s.world = bpy.data.worlds.new("sky"); w.use_nodes = True; nd, l = w.node_tree.nodes, w.node_tree.links; bg = nd.get("Background") or nd.new("ShaderNodeBackground"); wo = nd.get("World Output") or nd.new("ShaderNodeOutputWorld"); l.new(bg.outputs[0], wo.inputs[0])
    e = nd.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(REPO / "app/vr-expanding-world/sky/day.jpg")); l.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .9 * strength
    d = bpy.data.lights.new("sun", "SUN"); d.energy, d.angle, d.color = 3.4, .03, rgb("FFE3BF")[:3]; o = add("sun", d); o.rotation_euler = Vector((.72, .42, -.55)).to_track_quat("-Z", "Y").to_euler()


SHOTS = {1: ("gate", (2.3, 11, 2.35), 25, "1  Arrive", "A path, and a pale hill behind it."), 2: ("near", (1.70, 15.0, 1.40), 34, "2  Notice", "A stone with the same shape as the hill."),
         3: ("close", (1.66, 14.9, 1.22), 31, "3  Act", "Turn the stone. The word is underneath."), 4: ("close", (1.66, 14.9, 1.22), 31, "4  Recall", "Lay it down again. What was the word?")}


def picture(n):
    anchor, lid = build(n == 3); light(); s = bpy.context.scene; r = s.render; s.cycles.samples = OPT.samples; cam = add("cam", bpy.data.cameras.new("cam")); s.camera = cam
    if n:
        mark, at, lens, title, line = SHOTS[n]; r.resolution_x, r.resolution_y = OPT.width, OPT.width * 16 // 9; cam.location = (*MARKS[mark], EYE); cam.rotation_euler = (Vector(at) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens, cam.data.sensor_fit, cam.data.sensor_width, cam.data.clip_start, cam.data.clip_end = lens, "HORIZONTAL", 24, .05, 900
        if n == 3:
            t = text(PARTS["word"], .12, glow("ink3", "5A3A1E"), lid, (.165, .03, -.058), 0, "CENTER"); t.rotation_euler.x = math.pi; bpy.context.view_layer.update(); k = .27 / t.dimensions.x; t.scale = (k,) * 3
            line_up = [(-.165 + .14 * u, .06 - .16 * shape(u, 0), -.058) for u in [-1 + i / 14 for i in range(29)]]; add("icon", mesh("icon", line_up, [tuple(range(len(line_up)))], [glow("icon", "8A7F6C")]), (0, 0, 0), lid)
        fw = 24 / lens; ink, paper, grey = glow("ink", "1E2A36"), glow("paperc", "FBF3E4", 1.8), glow("grey", "4F5A65"); y = -fw * 16 / 9 / 2 + .05 * fw; x = -fw / 2 + .05 * fw; u = fw * .9
        [flat(q) for q in (rect("p", x, y, u, .17 * u, paper, cam, -1), text(title, .058 * u, ink, cam, (x + .05 * u, y + .098 * u, -.998)), text(line, .040 * u, grey, cam, (x + .05 * u, y + .038 * u, -.998)))]
    else:
        r.resolution_x, r.resolution_y = OPT.width * 3 // 4, OPT.width * 16 // 9; cam.data.type, cam.data.ortho_scale = "ORTHO", 36; cam.location = (1.4, 10, 80); cam.data.clip_end = 300; ink, hot = glow("m", "B3261E"), glow("l", "1E3A52")
        [bpy.data.objects.remove(o) for o in list(s.objects) if o.name.startswith("pine") and abs(o.location.x) < 6]
        a, b = Vector((*MARKS["near"], 6)), Vector((STONE.x, STONE.y, 6)) + LINE * 13; d = LINE.cross(Vector((0, 0, 1))) * .05; flat(add("line", mesh("line", [a - d, a + d, b + d, b - d], [(0, 1, 2, 3)], [hot])))
        for name, (mx, my) in MARKS.items(): flat(rect("dot", mx - .28, my - .28, .56, .56, ink, None, 6)); flat(text(name, .85, hot, None, (mx - 1.0, my - .3, 7), 0, "RIGHT"))
        flat(text("stone", .85, hot, None, (STONE.x + 1.5, STONE.y - .3, 7))); flat(text("to the hill", .85, hot, None, (b.x - 7.2, b.y - 1.0, 7)))
    r.filepath = str(OUT / ("plan.png" if n == 0 else f"beat-{n}.png")); bpy.ops.render.render(write_still=True); print("made", r.filepath, flush=True)


def main():
    if OUT == REPO or REPO in OUT.parents: raise SystemExit("Choose an --out folder outside the repo.")
    if not bpy.app.background or bpy.data.filepath: raise SystemExit("Use blender --background --factory-startup, never an open scene.")
    w = next((n for n in json.loads((REPO / "net/bashtat_net.json").read_text(encoding="utf-8"))["nodes"] if n["id"] == PARTS["net_id"]), None)
    if not w or w["text"] != PARTS["word"] or "stone" not in w["gloss"]: raise SystemExit("BashTat Net does not say таш means stone. Nothing was guessed.")
    OUT.mkdir(parents=True, exist_ok=True); build(); bpy.ops.export_scene.gltf(filepath=str(OUT / "stage.glb"), export_format="GLB", export_apply=True, export_yup=True)
    deps = bpy.context.evaluated_depsgraph_get(); print("triangles", sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(deps).data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"), "objects", sum(o.type == "MESH" for o in bpy.context.scene.objects), "bytes", (OUT / "stage.glb").stat().st_size)
    for n in map(int, OPT.only.split(",")): picture(n)


if __name__ == "__main__":
    main()
