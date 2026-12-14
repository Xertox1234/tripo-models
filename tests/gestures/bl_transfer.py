"""Transfer: motion on a skeleton with other names, bone rolls, rest pose and size comes out as a library
gesture that puts our rigs in the same pose."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import TEST_LIBRARY, make_biped, profile_for, tail_at  # noqa: E402
from gestures.build import make_context, write_action  # noqa: E402
from gestures.compare import compare  # noqa: E402
from gestures.dump import dump_rig  # noqa: E402
from gestures.rigmath import rig_height  # noqa: E402
from gestures.schema import SchemaError, load_body, load_gesture, save_gesture  # noqa: E402
from gestures.transfer import transfer_action  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())
body = load_body("biped")
wave = load_gesture("biped", "wave")          # the real one, recorded from Orb
FRAMES = (1, 12, 24, 36, 49)
HANDS = ("hand.L", "hand.R")


def write(rig, clip, gesture):
    write_action(rig, clip, gesture, make_context(rig, profile_for(rig)))


def hands(rig, clip, names=None):
    return {(f, h): tail_at(rig, clip, f, (names or {}).get(h, h)) / rig_height(rig) for f in FRAMES for h in HANDS}


# the motion as our reference-pose rig plays it
src = make_biped("Src")
write(src, "wave", wave)
want = hands(src, "wave")
want_dump = dump_rig(src)["wave"]

# the same motion on a foreign skeleton: other names, rolled bones, T-pose rest, 1.7 m tall, 40 extra bones
names = {b: "mixamorig:" + b.replace(".", "_") for b in src.pose.bones.keys()}
other = make_biped("Other", rename=names, roll_deg=40, arms="tpose", height=1.7)
bpy.context.view_layer.objects.active = other
bpy.ops.object.mode_set(mode="EDIT")
for i in range(40):
    eb = other.data.edit_bones.new(f"twist{i}")
    eb.head, eb.tail = (0, 0, 1), (0, 0.1, 1)
    eb.parent = other.data.edit_bones[names["torso"]]
bpy.ops.object.mode_set(mode="OBJECT")
assert len(other.data.bones) > 60
other_roles = json.loads(other["roles"])
ctx_o = make_context(other, profile_for(other), lean=False)   # too big for the lean check: fine for a source
write_action(other, "wave", wave, ctx_o)
got = hands(other, "wave", names)
assert max((got[k] - want[k]).length for k in want) < 0.02    # it really is the same motion, in body heights

# transfer it back into a gesture
g = transfer_action(other, bpy.data.actions["wave"], body, other_roles, "wave_back")
assert g.kind == "sampled" and g.body == "biped" and g.fps == 24 and g.keys[-1].frame == 49 and not g.loop
save_gesture(g, library_dir=tmp)
g = load_gesture("biped", "wave_back", tmp)

# on a third rig (A-pose, 0.6 m) the hands go to the same places, relative to height
dst = make_biped("Dst", arms="apose", height=0.6)
write(dst, "wave_back", g)
got = hands(dst, "wave_back")
worst = max((got[k] - want[k]).length for k in want)
assert worst < 0.02, worst
# and on the reference-pose rig it is the original motion, bone for bone
src2 = make_biped("Src2")
write(src2, "wave", g)
w = compare({"wave": want_dump}, {"wave": dump_rig(src2)["wave"]})["wave"]
assert w["deg"] < 1.0 and w["mm"] < 1.0, w

# a source built Y-up inside an object turned to stand it upright (as FBX imports are) gives the same gesture
import math  # noqa: E402
from mathutils import Matrix  # noqa: E402
other.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
other.rotation_euler = (math.pi / 2, 0, 0)
bpy.context.view_layer.update()
write_action(other, "wave", wave, make_context(other, profile_for(other), lean=False))
got = hands(other, "wave", names)
worst = max((got[k] - want[k]).length for k in want)
assert worst < 0.02, ("turned rig, applied", worst)
g_up = transfer_action(other, bpy.data.actions["wave"], body, other_roles, "wave_up")
src3 = make_biped("Src3")
write(src3, "wave_up", g_up)   # its own clip name: action names are shared by the whole file
w = compare({"wave": want_dump}, {"wave": dump_rig(src3)["wave_up"]})["wave"]
assert w["deg"] < 1.0 and w["mm"] < 1.0, ("turned source", w)

# bones the map leaves out are ignored; a required role with no bone is an error
no_fingers = {r: b for r, b in other_roles.items() if not r.startswith("fingers")}
g_nf = transfer_action(other, bpy.data.actions["wave"], body, no_fingers, "wave_nf")
assert all("fingers.L" not in (k.turns or {}) for k in g_nf.keys)
try:
    transfer_action(other, bpy.data.actions["wave"], body, {r: b for r, b in other_roles.items() if r != "head"}, "x")
    raise AssertionError("transferred without a head")
except SchemaError as e:
    assert "head" in str(e)

# a looping gesture ends where it starts
loop = transfer_action(other, bpy.data.actions["wave"], body, other_roles, "wave_loop", loop=True, trim=(5, 40))
assert loop.loop and loop.keys[-1].frame == 36
assert loop.keys[0].turns == loop.keys[-1].turns and loop.keys[0].root == loop.keys[-1].root

# Review Focus 4: a 30 fps source on an armature 100 units tall, scaled 0.01
# (the hop is written here by the engine, in the same units it is read back in; bl_deferred has a source
# keyed by hand at that scale, and bl_formats real FBX and BVH files)
fast = make_biped("Fast", height=100)
fast.scale = (0.01, 0.01, 0.01)
bpy.context.scene.render.fps = 30
write(fast, "hop", load_gesture("biped", "_test_hop30", TEST_LIBRARY))
g30 = transfer_action(fast, bpy.data.actions["hop"], body, json.loads(fast["roles"]), "hop24")
assert g30.fps == 24 and g30.keys[-1].frame == 24, g30.keys[-1].frame      # 29 intervals at 30 fps = 23.2 at 24
assert abs(max(k.root[2] for k in g30.keys) - 0.1) < 0.005, max(k.root[2] for k in g30.keys)
top = max(g30.keys, key=lambda k: k.root[2])
assert 11 <= top.frame <= 13, top.frame                                   # frame 15 of 30 fps is frame 12.2 of 24

# the command line, from a .blend
bpy.ops.wm.read_factory_settings(use_empty=True)
cli = make_biped("Cli", rename=names, arms="tpose", roll_deg=15)
write_action(cli, "wave", wave, make_context(cli, profile_for(cli)))
bpy.ops.wm.save_as_mainfile(filepath=str(tmp / "source.blend"))
(tmp / "map.json").write_text(cli["roles"])
B = [bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(REPO / "scripts/gestures/transfer.py"), "--"]
r = subprocess.run(B + ["--source", str(tmp / "source.blend"), "--map", str(tmp / "map.json"), "--body", "biped",
                        "--as", "wave_cli", "--library", str(tmp)], capture_output=True, text=True)
assert r.returncode == 0 and "[gestures] wave_cli:" in r.stdout, r.stdout[-1500:] + r.stderr[-1500:]
gc = load_gesture("biped", "wave_cli", tmp)
assert gc.keys[-1].frame == 49 and gc.kind == "sampled"
# a real file: the wave out as a .glb (Y-up, bones re-oriented by the importer) and back in
bpy.ops.export_scene.gltf(filepath=str(tmp / "wave.glb"), export_animation_mode="ACTIONS")
r = subprocess.run(B + ["--source", str(tmp / "wave.glb"), "--map", str(tmp / "map.json"), "--body", "biped",
                        "--as", "wave_glb", "--action", "wave", "--library", str(tmp)], capture_output=True, text=True)
assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
bpy.ops.wm.read_factory_settings(use_empty=True)
ref = make_biped("Ref")
write(ref, "wave", wave)
back = make_biped("Back")
write(back, "wave_glb", load_gesture("biped", "wave_glb", tmp))
for f in FRAMES:
    for h in HANDS:
        assert (tail_at(ref, "wave", f, h) - tail_at(back, "wave_glb", f, h)).length < 0.01, (f, h)

r = subprocess.run(B + ["--source", str(tmp / "nope.fbx"), "--map", str(tmp / "map.json"), "--body", "biped",
                        "--as", "x", "--library", str(tmp)], capture_output=True, text=True)
assert r.returncode != 0 and "nope.fbx" in r.stdout
print("bl_transfer ok")
