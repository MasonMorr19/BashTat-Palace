"""Run in Blender in factory background mode. Never point this at a working scene."""
from pathlib import Path
from math import radians
import bpy

if not bpy.app.background or bpy.data.filepath:
    raise SystemExit("Use blender --background --factory-startup --python render.py")
base = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base / 'overlook.glb'))
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 4
s.cycles.use_denoising = False
s.view_settings.view_transform = 'Standard'
s.render.resolution_x, s.render.resolution_y = 1440,810
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 94
bpy.ops.object.camera_add(location=(0,0,1.62), rotation=(radians(85),0,0))
s.camera = bpy.context.object
s.camera.data.lens = 21
s.camera.data.clip_end = 600
s.render.filepath = str(base / 'sunset.jpg')
bpy.ops.render.render(write_still=True)
