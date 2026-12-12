"""Orb v3: meet the Learning Studio tutor contract.

- Standard clip names (idle, wave, think, point, nod) plus new happy_hop and turn_point_up,
  keyed the same way as art/robot/build_orb.py (world-axis XYZ degrees per bone, standing arms).
- The visor glass becomes its own mesh "FaceScreen" with a FaceScreen material and a front-projected
  UV (v from the top in glTF), so the app's face screen draws on it. The modelled eyes are removed.
- Writes orb.layout.json for the app's ScreenLayout.

Usage: Blender -b orb_work_v2.blend -P make_tutor_v3.py -- OUT_BLEND OUT_GLB OUT_LAYOUT
"""
import bpy, bmesh, sys, json, math
from typing import cast
from mathutils import Euler, Quaternion, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out_blend, out_glb, out_layout = argv[0], argv[1], argv[2]
rig = bpy.data.objects["OrbRig"]
anim = rig.animation_data
assert anim is not None

# ---------- 1. standard clip names ----------
RENAME = {"orb_idle": "idle", "orb_wave": "wave", "orb_think": "think", "orb_point": "point", "orb_nod": "nod"}
for old, new in RENAME.items():
    bpy.data.actions[old].name = new
    for t in anim.nla_tracks:
        if t.name == old:
            t.name = new
            for s in t.strips:
                s.name = new

# ---------- 2. new clips, in Orb's own keying style ----------
Turn = tuple[float, float, float]
_STAND: dict[str, Turn] = {
    "shoulder.L": (0, -44, 0), "shoulder.R": (0, 44, 0),
    "elbow.L": (-10, 12, 0), "elbow.R": (-10, -12, 0),
    "hand.L": (0, 0, 80), "hand.R": (0, 0, -80),
}
def standing(turns: dict[str, Turn]) -> dict[str, Turn]:
    out = dict(turns)
    for side in ("L", "R"):
        if f"shoulder.{side}" not in turns:
            for joint in ("shoulder", "elbow", "hand"):
                out.setdefault(f"{joint}.{side}", _STAND[f"{joint}.{side}"])
    return out
_CROUCH: dict[str, Turn] = {"torso": (8, 0, 0), "head": (6, 0, 0), "shoulder.L": (25, -38, 0), "shoulder.R": (25, 38, 0)}
_ARMS_V: dict[str, Turn] = {"shoulder.L": (0, -118, 0), "shoulder.R": (0, 118, 0), "elbow.L": (0, -12, 0), "elbow.R": (0, 12, 0), "head": (-12, 0, 0)}
_ARMS_HALF: dict[str, Turn] = {"shoulder.L": (0, -70, 0), "shoulder.R": (0, 70, 0), "elbow.L": (0, 35, 0), "elbow.R": (0, -35, 0)}
_TUCK: dict[str, Turn] = {"leg.L": (-22, -8, 0), "leg.R": (-22, 8, 0), "knee.L": (40, 0, 0), "knee.R": (40, 0, 0)}
_FINGER: dict[str, Turn] = {"finger0.R": (0, -75, 0), "finger1.R": (0, -75, 0), "finger2.R": (0, -75, 0), "thumb.R": (0, -40, 0)}
# Facing away, right upper arm out level and the forearm straight up with one finger raised.
# The big helmet hides an arm raised higher than this (tried 145-160 degrees: it vanishes behind the head).
_POINT_UP: dict[str, Turn] = {"root": (0, 0, 180), "shoulder.R": (0, 100, 0), "elbow.R": (0, 60, 0),
                              "hand.R": (0, 15, 0), "head": (-16, 14, 0), "torso": (0, -3, 0), **_FINGER}
_HALF_TURN: dict[str, Turn] = {"root": (0, 0, 90), "shoulder.R": (0, 60, 0), "head": (0, 6, 0)}
NEW_CLIPS: dict[str, list[tuple[int, dict[str, Turn], float]]] = {
    # Same timing as the robot's: crouch, a happy jump with arms in a V, a smaller second bounce.
    "happy_hop": [
        (1, {}, 0.0),
        (6, _CROUCH, 0.0),
        (13, {**_ARMS_V, **_TUCK}, 0.055),
        (20, {**_CROUCH, **_ARMS_HALF}, 0.0),
        (25, _ARMS_V, 0.025),
        (30, {}, 0.0),
        (37, {}, 0.0),
    ],
    # Turns to face what's behind him (the lesson), points up at it twice, turns back.
    "turn_point_up": [
        (1, {}, 0.0),
        (13, _HALF_TURN, 0.0),
        (25, _POINT_UP, 0.0),
        (37, {**_POINT_UP, "elbow.R": (0, 72, 0), "hand.R": (0, 22, 0)}, 0.0),
        (49, _POINT_UP, 0.0),
        (61, _HALF_TURN, 0.0),
        (73, {}, 0.0),
    ],
}
def bone_turn(bone: bpy.types.Bone, degrees: Turn) -> Quaternion:
    rest = bone.matrix_local.to_3x3()
    turn = Euler([math.radians(d) for d in degrees], "XYZ").to_matrix()
    return (rest.inverted() @ turn @ rest).to_quaternion()

root = rig.pose.bones["root"]
up = root.bone.matrix_local.to_3x3().inverted()
for name, keys in NEW_CLIPS.items():
    act = bpy.data.actions.get(name)
    if act:
        bpy.data.actions.remove(act)
    anim.action = bpy.data.actions.new(name)
    previous: dict[str, Quaternion] = {}
    for frame, key, lift in keys:
        turns = standing(key)
        for pb in rig.pose.bones:
            q = bone_turn(pb.bone, turns.get(pb.name, (0, 0, 0)))
            if pb.name in previous and q.dot(previous[pb.name]) < 0:
                q.negate()
            previous[pb.name] = q
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame)
        root.location = up @ Vector((0, 0, lift))
        root.keyframe_insert("location", frame=frame)
    action = anim.action
    anim.action = None
    track = anim.nla_tracks.new(); track.name = name
    track.strips.new(name, 1, action); track.mute = True
anim.action = bpy.data.actions["idle"]
for pb in rig.pose.bones:
    pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)

# ---------- 3. bake modifiers, drop helpers ----------
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.modifiers and not o.hide_render:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        o.modifiers.clear(); o.data = me
for o in [o for o in bpy.data.objects if o.name.endswith(("_nsrc", "_original", "_QR"))]:
    bpy.data.objects.remove(o)

# ---------- 4. FaceScreen from the visor glass ----------
head = bpy.data.objects["OrbHeadShell"]
glass_i = [i for i, m in enumerate(head.data.materials) if m and m.name == "OrbGlass"][0]
screen = head.copy(); screen.data = head.data.copy(); screen.name = "FaceScreen"; screen.data.name = "FaceScreen"
for c in head.users_collection:
    c.objects.link(screen)
hmw = head.matrix_world
def is_visor(f: bmesh.types.BMFace) -> bool:
    # Glass faces at the front of the helmet. A few stray glass faces sit at the back; they stay in the shell.
    return f.material_index == glass_i and all((hmw @ v.co).y < -0.12 for v in f.verts)
def keep_only(obj: bpy.types.Object, keep_glass: bool) -> None:
    bm = bmesh.new(); bm.from_mesh(cast(bpy.types.Mesh, obj.data))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if is_visor(f) != keep_glass], context="FACES")
    # Deleting faces leaves their vertices behind; loose ones would stretch the UV box.
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(cast(bpy.types.Mesh, obj.data)); bm.free()
keep_only(screen, True)
keep_only(head, False)

mat = bpy.data.materials.new("FaceScreen")
mat.use_nodes = True
nt = mat.node_tree; assert nt is not None
bsdf = cast(bpy.types.ShaderNodeBsdfPrincipled, nt.nodes.get("Principled BSDF"))
inp = bsdf.inputs
cast(bpy.types.NodeSocketColor, inp["Base Color"]).default_value[:] = (0.002, 0.002, 0.0023, 1)
cast(bpy.types.NodeSocketFloat, inp["Roughness"]).default_value = 0.08
cast(bpy.types.NodeSocketFloat, inp["Metallic"]).default_value = 0.0
cast(bpy.types.NodeSocketFloat, inp["Coat Weight"]).default_value = 1.0
cast(bpy.types.NodeSocketFloat, inp["Coat Roughness"]).default_value = 0.0
smesh = cast(bpy.types.Mesh, screen.data)
smesh.materials.clear(); smesh.materials.append(mat)

# Front projection in world space at rest: u across the visor, v up. glTF flips v, so the app sees v from the top.
mw = screen.matrix_world
pts = [mw @ v.co for v in smesh.vertices]
x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
while smesh.uv_layers:
    smesh.uv_layers.remove(smesh.uv_layers[0])
uv = smesh.uv_layers.new(name="FaceUV")
for loop in smesh.loops:
    p = mw @ smesh.vertices[loop.vertex_index].co
    # The viewer sees Orb from -Y, so his left (+x) is on the viewer's right: u grows with x.
    uv.data[loop.index].uv = ((p.x - x0) / (x1 - x0), (p.z - z0) / (z1 - z0))

# ---------- 5. layout from the old eyes, then remove them ----------
eyes = [bpy.data.objects[n] for n in ("OrbEye.L", "OrbEye.R")]
ex, ez, eh = [], [], []
for e in eyes:
    ws = [e.matrix_world @ Vector(c) for c in e.bound_box]
    ex.append(abs(sum(c.x for c in ws) / 8 - (x0 + x1) / 2))
    ez.append(sum(c.z for c in ws) / 8)
    eh.append((max(c.z for c in ws) - min(c.z for c in ws)) / 2)
w, h = x1 - x0, z1 - z0
layout = {"uvAspect": round(w / h, 5), "eyeU": round(sum(ex) / 2 / w, 4),
          "eyeV": round((sum(ez) / 2 - z0) / h, 4), "eyeRadiusV": round(sum(eh) / 2 / h, 4)}
for e in eyes:
    bpy.data.objects.remove(e)
with open(out_layout, "w") as f:
    json.dump(layout, f)
print("[v3] layout", layout, "visor m", round(w, 4), round(h, 4))

# Only the face screen needs UVs. Drop the rest so optimize can keep attributes without bloat
# (run gltf-transform with --prune-attributes false, or the face UVs are stripped).
for o in bpy.data.objects:
    if o.type == "MESH" and o is not screen:
        m = cast(bpy.types.Mesh, o.data)
        while m.uv_layers:
            m.uv_layers.remove(m.uv_layers[0])
rig.data.pose_position = "POSE"
bpy.ops.wm.save_as_mainfile(filepath=out_blend, copy=True)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format="GLB", export_apply=True,
                          export_animations=True, export_animation_mode="ACTIONS", use_visible=True)
print("[v3] actions", sorted(a.name for a in bpy.data.actions))
