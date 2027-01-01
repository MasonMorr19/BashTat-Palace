"""Short looping clips for words you can taste: honey, tea, water.   blender --background --factory-startup --python sense_clips.py -- --repo PATH --out PATH [--only honey]
Writes PNG frames (48 at 16 a second). Keep sound_river.py and market_level.py in the same folder. Tested with Blender 5.3.1."""
import argparse, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from sound_river import Mat, add, mesh, rgb
from tree_level import tube
from market_level import lathe
N = 48


def build(repo, kind, size, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; r = s.render; r.engine = "CYCLES"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 7; r.use_persistent_data = True
    r.resolution_x = r.resolution_y = size; r.image_settings.file_format = "PNG"; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .4
    w = s.world = bpy.data.worlds.new("w"); w.use_nodes = True; n = w.node_tree.nodes; bg = n.get("Background") or n.new("ShaderNodeBackground"); wo = n.get("World Output") or n.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0], wo.inputs[0]); bg.inputs[0].default_value = rgb("E9DCC6"); bg.inputs[1].default_value = .7
    def m(name, c, rough=.5, **k):
        x = Mat(name).put("Base Color", rgb(c)).put("Roughness", rough); [x.put(a.replace("_", " "), v) for a, v in k.items()]; return x.m
    add("floor", mesh("floor", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], [m("cloth", {"honey": "3C5A6E", "tea": "A8502F", "water": "7FB7C4"}[kind], .9)]))
    for loc, e, sz, c in (((-2.5, -2, 3.5), 190, 1.5, "FFE2B8"), ((2.8, 1.6, 2.4), 120, 1.2, "CFE2FF"), ((-3.2, 1.2, 1.6), 60, 1.2, "FFD9A0")):
        d = bpy.data.lights.new("a", "AREA"); d.energy, d.size, d.color = e, sz, rgb(c)[:3]; o = add("a", d, loc); o.rotation_euler = (Vector((0, 0, .5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    liquid = {"honey": m("honey", "E8930C", .08, Transmission_Weight=.45, IOR=1.49), "tea": m("tea", "A3430F", .05, Transmission_Weight=.35, IOR=1.33), "water": m("water", "8FD6EC", .05, Transmission_Weight=.35, IOR=1.33)}[kind]
    if kind == "tea":
        bpy.ops.import_scene.gltf(filepath=str(repo / "app/vr-expanding-world/physical/world-props/tea_cup.glb")); ms = [o for o in s.objects if o.type == "MESH" and o.name not in ("floor",)]; bpy.context.view_layer.update()
        top = max((o.matrix_world @ v.co).z for o in ms for v in o.data.vertices); k = .62 / top
        for o in [o for o in s.objects if o.parent is None and (o in ms or o.type == "EMPTY")]: o.scale *= k; o.location *= k
        R, level, hi = .0, .50, .62
        bpy.context.view_layer.update(); rim = [o.matrix_world @ v.co for o in ms for v in o.data.vertices if (o.matrix_world @ v.co).z > .6]; cx = sorted(p.y for p in rim); R = (cx[-1] - cx[0]) / 2 * .90; C = Vector((0, (cx[-1] + cx[0]) / 2, 0))
    elif kind == "water":
        g = m("glass", "F4FBFF", .02, Transmission_Weight=1.0, IOR=1.08); lathe("glass", [(0, 0), (.27, 0), (.33, .95), (.315, .95), (.25, .04), (0, .04)], 48, [g]); R, level, C = .30, .62, Vector((0, 0, 0))
        lathe("fill", [(0, .05), (.245, .05), (.296, .62)], 48, [liquid])
    else:
        bowl = m("bowl", "F3E6CF", .35); lathe("bowl", [(0, 0), (.26, 0), (.30, .05), (.55, .34), (.58, .38), (.55, .39), (.50, .34), (.26, .08), (0, .06)], 56, [bowl]); R, level, C = .49, .31, Vector((0, 0, 0))
        wood = m("dipper", "B87B3F", .5); pr = [(0, 1.16)]
        for i in range(6): z = 1.18 + i * .055; q = .15 * math.sin(math.pi * (i + .9) / 6.8); pr += [(q * .55, z), (q, z + .012), (q, z + .034), (q * .55, z + .046)]
        d = add("dip", None); lathe("dipper", pr + [(.028, 1.54), (.026, 2.6), (0, 2.62)], 32, [wood], (0, 0, 0), d); lathe("coat", [(0, 1.10), (.05, 1.13), (.13, 1.22), (.158, 1.32), (.12, 1.44), (.04, 1.50)], 32, [liquid], (0, 0, 0), d)
    cam = add("cam", bpy.data.cameras.new("cam"), (0, -2.9, 1.75)); s.camera = cam; cam.data.lens = 50; at = Vector((0, 0, .62)); cam.rotation_euler = (at - cam.location).to_track_quat("-Z", "Y").to_euler()
    live = []
    def pose(f):
        for o in live: bpy.data.meshes.remove(o.data)
        live.clear(); t = math.tau * f / N; rows, seg = [], 26
        for i in range(seg + 1):
            q = R * i / seg; z = level + (.016 if kind != "honey" else .0) * math.cos(q / R * 20 - 3 * t) * math.exp(-q / R * 2.2) + (.085 * math.exp(-(q / .12) ** 2) * (1 + .18 * math.cos(q * 70 - 2 * t)) if kind == "honey" else 0); rows.append((q, z))
        live.append(lathe("surface", rows, 48, [liquid], C)); H = 1.13 if kind == "honey" else 2.4; top, base = (.045, .016) if kind == "honey" else (.045, .03); P, A = [], []
        for i in range(25):
            u = i / 24; sway = (.018 * math.sin(t + 3 * u) * (1 - u) * u * 3 if kind == "honey" else .006 * math.sin(3 * t + 9 * u)); P.append(C + Vector((sway, sway * .6, H + (level + .03 - H) * u))); A.append(base + (top - base) * (1 - u) ** 2.2 + (.05 * max(0, u - .93) / .07 if kind == "honey" else .004 * math.sin(4 * t + 22 * u)))
        v, fs = tube(P, A, 16); live.append(add("stream", mesh("stream", v, fs, [liquid], True)))
        if kind != "honey":
            for i in range(7):
                a = i * 2.4; h = ((f / N * 2 + i / 7) % 1); q = R * (.12 + .5 * h); live.append(lathe("drop", [(0, -.014), (.012, 0), (0, .014)], 8, [liquid], C + Vector((q * math.cos(a), q * math.sin(a), level + .25 * h * (1 - h) * 2))))
    return pose


def main():
    a = argparse.ArgumentParser(prog="sense_clips.py"); a.add_argument("--repo", type=Path, required=True); a.add_argument("--out", type=Path, required=True); a.add_argument("--only", default="honey,tea,water"); a.add_argument("--size", type=int, default=400); a.add_argument("--samples", type=int, default=14); a.add_argument("--step", type=int, default=1)
    o = a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); s = bpy.context.scene
    for k in o.only.split(","):
        pose = build(o.repo.resolve(), k, o.size, o.samples); d = o.out.resolve() / k; d.mkdir(parents=True, exist_ok=True)
        for f in range(0, N, o.step):
            p = d / f"{f:03d}.png"
            if p.is_file(): continue
            pose(f); bpy.context.scene.render.filepath = str(p); bpy.ops.render.render(write_still=True)
        print("made", k, flush=True)


if __name__ == "__main__":
    main()
