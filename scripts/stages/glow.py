"""Glow stage: re-tint the emission map of an already-built blend (see glowtint.py).

  .venv/bin/python scripts/stages/run.py NAME glow [--src BLEND] [--out DIR] [--tint #RRGGBB] [--mix 0.85] [--push 1.0] [--strength S]

Opens --src (default work/<file>_face.blend), recolours the image <Prefix>Emissive with
[slim.glow] tint / tint_mix (or --tint / --mix), sets the body's emission strength to
[slim.glow] strength (or --strength), and saves <out>/<file>_face.blend, so fit-export
can rebuild the web GLB from it (`fit-export --src <out>/<file>_face.blend --out <out>`).
For a character not built yet, put tint in [slim.glow] and slim.py applies it at stage 6.
"""
import sys
from pathlib import Path
from typing import cast

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Ctx, log  # noqa: E402
from glowtint import tint  # noqa: E402

ctx = Ctx([("--src", {"default": None}), ("--tint", {"default": None}), ("--mix", {"type": float, "default": None}),
           ("--strength", {"type": float, "default": None}), ("--push", {"type": float, "default": None})])
src = Path(ctx.args.src) if ctx.args.src else ctx.dir / "work" / f"{ctx.file}_face.blend"
bpy.ops.wm.open_mainfile(filepath=str(src))

g = ctx.section("slim").get("glow", {})
target = ctx.args.tint or g.get("tint")
mix = ctx.args.mix if ctx.args.mix is not None else float(g.get("tint_mix", 0.85))
if not target:
    sys.exit("no tint: give --tint or [slim.glow] tint")

P = ctx.prefix
old = bpy.data.images.get(f"{P}Emissive")
if old is None:
    sys.exit(f"no image {P}Emissive in {src}")
size = cast(tuple[int, int], tuple(old.size))
w, h = size
px = np.array(old.pixels[:], dtype=np.float32).reshape(h, w, 4)
push = ctx.args.push if ctx.args.push is not None else float(g.get("tint_push", 1.0))
new_rgb = tint(px[..., :3], cast(str, target), mix, push)
px[..., :3] = new_rgb
old.name = f"{P}Emissive_painted"
emi = bpy.data.images.new(f"{P}Emissive", w, h, alpha=False)
emi.pixels[:] = px.ravel()
emi.pack()
users = 0
for mat in bpy.data.materials:
    if mat.node_tree is None:
        continue
    for n in mat.node_tree.nodes:
        if n.bl_idname == "ShaderNodeTexImage" and cast(bpy.types.ShaderNodeTexImage, n).image == old:
            cast(bpy.types.ShaderNodeTexImage, n).image = emi
            users += 1
bpy.data.images.remove(old)
if users == 0:
    sys.exit(f"{P}Emissive was not used by any material")
strength = ctx.args.strength if ctx.args.strength is not None else g.get("strength")
if strength is not None:
    body = bpy.data.materials.get(f"{P}Body")
    assert body is not None
    nt = cast(bpy.types.ShaderNodeTree, body.node_tree)
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    sock = cast(bpy.types.NodeSocketFloat, bsdf.inputs["Emission Strength"])
    sock.default_value = float(strength)
log("glow", f"tinted {P}Emissive toward {target} (mix {mix}, push {push}), {users} node(s); emission strength {strength}")
out = ctx.out("face.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
log("glow", "saved", out)
