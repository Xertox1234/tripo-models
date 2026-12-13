"""Probe work/alto_slim.blend before the material fix (stage 6).

Run from the repo root, sandbox off (it renders):
  Blender -b --factory-startup characters/alto/work/alto_slim.blend -P characters/alto/work/probe_slim.py
Writes to work/probe/:
- head_wire.png, head_solid.png: head-on close-ups of the head, to see whether the face plate has
  modelled eye sockets or a stepped rim;
- base_1k.png: the base colour map at 1,024 px, to look at the painted glow;
and prints, per body region (by rest position), the colour statistics of the amber paint and of
the body, which set the thresholds in fix_material.py.
"""
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "characters/alto/work/probe"
OUT.mkdir(exist_ok=True)
scene = bpy.context.scene
assert scene is not None
obj = bpy.data.objects["AltoBody"]
mesh = cast(bpy.types.Mesh, obj.data)
height = max(v.co.z for v in mesh.vertices)

# Head close-ups (workbench).
cam_data = bpy.data.cameras.new("ProbeCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 0.42
cam = bpy.data.objects.new("ProbeCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = scene.render.resolution_y = 1024
scene.render.image_settings.file_format = "PNG"
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "SINGLE"
sh.single_color = (0.8, 0.8, 0.8)
sh.show_cavity = True
wire = cast(bpy.types.WireframeModifier, obj.modifiers.new("wire", "WIREFRAME"))
wire.thickness = 0.0006
wire.use_replace = False
wire.show_render = False
for name, d in (("head", (0, -1, 0)), ("head_34", (-0.6, -0.8, 0.1)), ("head_side", (-1, 0, 0))):
    dv = Vector(d).normalized()
    cam.location = Vector((0, 0, 0.82 * height)) + dv * 5
    cam.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    for tag, on in (("solid", False), ("wire", True)):
        wire.show_render = on
        scene.render.filepath = str(OUT / f"{name}_{tag}.png")
        bpy.ops.render.render(write_still=True)
obj.modifiers.remove(wire)

# The base colour map, small, to look at.
mat = bpy.data.materials["AltoBody"]
tree = mat.node_tree
assert tree is not None
ins = cast(bpy.types.NodeInputs, tree.nodes["Principled BSDF"].inputs)
links = cast(bpy.types.NodeSocket, ins["Base Color"]).links
assert links is not None
base_img = cast(bpy.types.ShaderNodeTexImage, links[0].from_node).image
assert base_img is not None
W0 = base_img.size[0]
full = np.empty(W0 * W0 * 4, dtype=np.float32)
base_img.pixels.foreach_get(full)
full = full.reshape(W0, W0, 4)
small = base_img.copy()
small.scale(1024, 1024)
small.filepath_raw = str(OUT / "base_1k.png")
small.file_format = "PNG"
small.save()

# Colour statistics by vertex region: sample the map at every loop's UV.
uv_layer = mesh.uv_layers.active
assert uv_layer is not None
uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
uv_layer.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
lv = np.empty(len(mesh.loops), dtype=np.int32)
mesh.loops.foreach_get("vertex_index", lv)
co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
mesh.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)[lv]
px = np.clip((uv * W0).astype(int), 0, W0 - 1)
rgb = full[px[:, 1], px[:, 0], :3]
r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
mx = rgb.max(axis=1)
sat = (mx - rgb.min(axis=1)) / np.maximum(mx, 1e-6)
warm = r - b
x, y, z = co[:, 0], co[:, 1], co[:, 2] / height
print(f"[probe] height {height:.3f}; all loops: mean rgb {rgb.mean(0).round(3)}, value pct "
      f"{np.percentile(mx, [5, 25, 50, 75, 95]).round(3)}")
regions = {
    "ears z>0.90": z > 0.90,
    "head top 0.80-0.90": (z > 0.80) & (z < 0.90),
    "face front 0.70-0.88 y<-0.10": (z > 0.70) & (z < 0.88) & (y < -0.10),
    "chest front 0.50-0.68 y<-0.10": (z > 0.50) & (z < 0.68) & (y < -0.10) & (np.abs(x) < 0.12),
    "belly front 0.25-0.50 y<-0.10": (z > 0.25) & (z < 0.50) & (y < -0.10),
    "back y>0.08": (y > 0.08) & (z > 0.3),
    "arms |x|>0.25": np.abs(x) > 0.25,
    "ankles z<0.12": z < 0.12,
}
for name, m in regions.items():
    if not m.any():
        print(f"[probe] {name}: no loops")
        continue
    amber = m & (warm > 0.25) & (sat > 0.4)
    print(f"[probe] {name}: n {int(m.sum())}, mean rgb {rgb[m].mean(0).round(3)}, sat p50/p95 "
          f"{np.percentile(sat[m], [50, 95]).round(2)}, warm(r-b) p50/p95/p99 "
          f"{np.percentile(warm[m], [50, 95, 99]).round(2)}, amber loops {int(amber.sum())}"
          + (f" amber mean rgb {rgb[amber].mean(0).round(3)}" if amber.any() else ""))
# The wash: pale, low-saturation texels and their hue.
pale = (mx > 0.6) & (sat < 0.3)
print(f"[probe] pale wash loops {int(pale.sum())} ({pale.mean() * 100:.1f}%), mean rgb "
      f"{rgb[pale].mean(0).round(3) if pale.any() else None}, warm p50/p95 "
      f"{np.percentile(warm[pale], [50, 95]).round(2) if pale.any() else None}")
print(f"[probe] ear z range: top 200 verts z/h {np.sort(z)[-200:].min():.3f}..1.0; "
      f"x of loops with z>0.93: {np.percentile(np.abs(x[z > 0.93]), [0, 50, 100]).round(3)}")
