"""Stage 7, rig-character: build the deform rig from the config, bind, fix weights.

  Blender -b --factory-startup -P scripts/stages/rig.py -- --character NAME [--out DIR] [--src BLEND]

Reads work/<file>_slim.blend (or --src), writes <file>_rig.blend.
Config [rig]:
  weights = "voxel" (default: heat weights on a closed voxel proxy, copied to the body; Meshy meshes
            self-intersect and plain heat weighting fails on them) or "heat" (on the body itself).
  voxel_size = 0.006
  [[rig.bones]] name, head [x,y,z], tail [x,y,z], parent, connect (bool), side (bool: make .L at +x and
            .R mirrored; "{s}" in name/parent becomes L or R), or chain = n (n connected bones from head
            to tail named name.format(i=1..n), e.g. "tail_{i:02d}"). "root" does not deform.
  template = "biped" | "quadruped": place the bones from landmarks probed on the body
            (scripts/stages/rig_templates.py) when no [[rig.bones]] are given, or with --template.
            Options: ears, tail (biped, default false), tail_bones (quadruped, default 6, 0 = none),
            [rig.adjust] bone = {head=[dx,dy,dz], tail=[...]} offsets (.L side; .R mirrors).
            Writes work/<file>_template_bones.toml (paste into character.toml to freeze the rig).
            With both bones and a template, logs how far each template joint is from the config's.
  [[rig.fix]] weight fixes, applied in order:
    kind="fade": groups (names, "*" wildcard), axis z | y | x | absx, range [lo, hi], keep "below" or
                 "above"; the weight taken goes to `to`. Optional keep_if_z_above (full weight above).
    kind="take": group takes over vertices by f = product of smoothsteps over z / absx ranges
                 ({z=[lo,hi], absx=[lo,hi]}: z rising, absx falling); other groups scale by 1-f.
Weights end limited to 4 per vertex and normalised.
"""
import fnmatch
import sys
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import Ctx, activate, copy_weights, log, sstep  # noqa: E402

ctx = Ctx([("--src", {"default": None}), ("--template", {"default": None})])
cfg = ctx.section("rig")
P = ctx.prefix
src = Path(ctx.args.src) if ctx.args.src else ctx.dir / "work" / f"{ctx.file}_slim.blend"

bpy.ops.wm.open_mainfile(filepath=str(src))
template = ctx.args.template or cfg.get("template")
use_template = bool(ctx.args.template) or (template and not cfg.get("bones"))
if template:
    from rig_templates import bones_toml, template_bones
    tb = template_bones(str(template), ctx.body, cfg)
    ctx.out("template_bones.toml").write_text(bones_toml(tb))
    log("rig", f"template {template}: {len(tb)} bone entries -> {ctx.out('template_bones.toml').name}")
    if cfg.get("bones") and not ctx.args.template:
        hh = max(v.co.z for v in cast(bpy.types.Mesh, ctx.body.data).vertices)
        ref = {b["name"]: b for b in cast(list[dict[str, Any]], cfg["bones"])}
        errs = []
        for b in tb:
            if b["name"] in ref and b["name"] != "root":
                for end in ("head", "tail"):
                    e = (Vector(b[end]) - Vector(ref[b["name"]][end])).length / hh * 100
                    errs.append(e)
                log("rig", f"  template vs config {b['name']}: head "
                    f"{(Vector(b['head']) - Vector(ref[b['name']]['head'])).length / hh * 100:.1f}% "
                    f"tail {(Vector(b['tail']) - Vector(ref[b['name']]['tail'])).length / hh * 100:.1f}% of height")
        if errs:
            log("rig", f"template vs config: mean {sum(errs) / len(errs):.1f}% max {max(errs):.1f}% of height")
    if use_template:
        cfg = dict(cfg, bones=tb)

Bone = tuple[tuple[float, float, float], tuple[float, float, float], str | None, bool]
bones: dict[str, Bone] = {}
for b in cast(list[dict[str, Any]], cfg["bones"]):
    if b.get("chain"):  # n bones evenly from head to tail: name "tail_{i:02d}", parent of the first
        n = int(b["chain"]); h0 = Vector(b["head"]); t0 = Vector(b["tail"])
        for i in range(n):
            nm = str(b["name"]).format(i=i + 1)
            par = str(b["parent"]) if i == 0 else str(b["name"]).format(i=i)
            bones[nm] = (tuple(h0.lerp(t0, i / n)), tuple(h0.lerp(t0, (i + 1) / n)), par, i > 0)  # type: ignore[assignment]
        continue
    sides = ("L", "R") if b.get("side") else ("",)
    for s in sides:
        m = -1.0 if s == "R" else 1.0
        name = str(b["name"]).replace("{s}", s)
        parent = b.get("parent")
        parent = str(parent).replace("{s}", s) if parent else None
        h, t = b["head"], b["tail"]
        bones[name] = ((h[0] * m, h[1], h[2]), (t[0] * m, t[1], t[2]), parent, bool(b.get("connect", False)))

scene = bpy.context.scene
vl = bpy.context.view_layer
assert scene is not None and vl is not None
body = ctx.body
mesh = cast(bpy.types.Mesh, body.data)

arm_data = bpy.data.armatures.new(f"{P}Rig")
rig = bpy.data.objects.new(f"{P}Rig", arm_data)
scene.collection.objects.link(rig)
vl.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, _p, _c) in bones.items():
    eb = arm_data.edit_bones.new(name)
    eb.head, eb.tail = Vector(h), Vector(t)
    eb.roll = 0.0
for name, (_h, _t, parent, conn) in bones.items():
    eb = arm_data.edit_bones[name]
    if parent:
        eb.parent = arm_data.edit_bones[parent]
        eb.use_connect = conn
    eb.use_deform = name != "root"
bpy.ops.object.mode_set(mode="OBJECT")
log("rig", f"{len(arm_data.bones)} bones")


def bind(target: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    rig.select_set(True)
    vl.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")


mode = cfg.get("weights", "voxel")
if mode == "heat":
    bind(body)
else:
    proxy = cast(bpy.types.Object, body.copy())
    proxy.data = body.data.copy()
    proxy.name = f"{P}Proxy"
    scene.collection.objects.link(proxy)
    proxy.modifiers.clear()
    rm = cast(bpy.types.RemeshModifier, proxy.modifiers.new("vox", "REMESH"))
    rm.mode = "VOXEL"
    rm.voxel_size = float(cfg.get("voxel_size", 0.006))
    activate(proxy)
    bpy.ops.object.modifier_apply(modifier="vox")
    pm = cast(bpy.types.Mesh, proxy.data)
    bind(proxy)
    p_unw = sum(1 for v in pm.vertices if not any(g.weight > 0 for g in v.groups))
    log("rig", f"proxy {len(pm.vertices)} verts, unweighted {p_unw}")
    assert p_unw < len(pm.vertices) * 0.01, "heat weighting failed on the proxy"
    copy_weights(proxy, body)
    bpy.data.objects.remove(proxy, do_unlink=True)
    body.parent = rig
    am = cast(bpy.types.ArmatureModifier, body.modifiers.new("Armature", "ARMATURE"))
    am.object = rig
unweighted = sum(1 for v in mesh.vertices if not any(g.weight > 0 for g in v.groups))
log("rig", f"{mode} weights: {len(body.vertex_groups)} groups, unweighted verts {unweighted}")
assert unweighted == 0

groups = body.vertex_groups


def ids(patterns: list[str]) -> set[int]:
    return {vg.index for vg in groups if any(fnmatch.fnmatchcase(vg.name, p) for p in patterns)}


def coord(co: Vector, axis: str) -> float:
    return abs(co.x) if axis == "absx" else float(getattr(co, axis))


for fix in cast(list[dict[str, Any]], cfg.get("fix", [])):
    kind = fix["kind"]
    changed = 0
    if kind == "fade":
        src_ids = ids(list(fix["groups"]))
        lo, hi = fix["range"]
        axis = fix.get("axis", "z")
        below = fix.get("keep", "below") == "below"
        to = groups[fix["to"]]
        z_full = fix.get("keep_if_z_above")
        for v in mesh.vertices:
            give = 0.0
            for g in v.groups:
                if g.group in src_ids and g.weight > 0:
                    u = sstep(lo, hi, coord(v.co, axis))
                    keep = 1.0 - u if below else u
                    if z_full is not None and v.co.z > z_full:
                        keep = 1.0
                    give += g.weight * (1 - keep)
                    g.weight *= keep
            if give > 1e-4:
                to.add([v.index], give, "ADD"); changed += 1
    elif kind == "take":
        tg = groups[fix["group"]]
        for v in mesh.vertices:
            f = 1.0
            if "z" in fix:
                f *= sstep(fix["z"][0], fix["z"][1], v.co.z)
            if "absx" in fix:
                f *= 1.0 - sstep(fix["absx"][0], fix["absx"][1], abs(v.co.x))
            if f > 1e-3:
                cur = 0.0
                for g in v.groups:
                    if g.group == tg.index:
                        cur = g.weight
                    else:
                        g.weight *= 1.0 - f
                tg.add([v.index], cur * (1.0 - f) + f, "REPLACE"); changed += 1
    else:
        raise ValueError(f"unknown fix kind {kind}")
    log("rig", f"fix {kind} {fix.get('groups', fix.get('group'))}: {changed} verts")

bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
vl.objects.active = body
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")
over4 = sum(1 for v in mesh.vertices if sum(1 for g in v.groups if g.weight > 0) > 4)
log("rig", f"verts over 4 influences {over4}")
for vg in body.vertex_groups:
    n = sum(1 for v in mesh.vertices for g in v.groups if g.group == vg.index and g.weight > 0.5)
    log("rig", f"  {vg.name}: {n} verts > 0.5")
out = ctx.out("rig.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
log("rig", "saved", out)
