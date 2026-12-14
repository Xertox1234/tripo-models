"""Transfer from real files in the two formats most motion comes in: FBX (written by Blender's exporter)
and BVH (a file written out by hand here, Y-up and facing +Z as motion-capture files are)."""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import make_biped, profile_for, tail_at  # noqa: E402
from gestures.build import make_context, write_action  # noqa: E402
from gestures.schema import load_gesture  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
tmp = Path(tempfile.mkdtemp())
B = [bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(REPO / "scripts/gestures/transfer.py"),
     "--", "--body", "biped", "--library", str(tmp)]
FRAMES = (1, 12, 24, 36, 49)
HANDS = ("hand.L", "hand.R")


def run(args):
    r = subprocess.run(B + args, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def write(rig, clip, gesture):
    write_action(rig, clip, gesture, make_context(rig, profile_for(rig)))


# ---- FBX: Orb's wave on a T-pose rig with rolled bones, out through the exporter and back in
names = {b: "mixamorig:" + b.replace(".", "_") for b in make_biped("Names").pose.bones.keys()}
bpy.ops.wm.read_factory_settings(use_empty=True)
src = make_biped("Src", rename=names, arms="tpose", roll_deg=15)
write(src, "wave", load_gesture("biped", "wave"))
src.animation_data.action = bpy.data.actions["wave"]
(tmp / "map.json").write_text(src["roles"])
bpy.ops.export_scene.fbx(filepath=str(tmp / "wave.fbx"), object_types={"ARMATURE"}, bake_anim=True, add_leaf_bones=False)
args = ["--source", str(tmp / "wave.fbx"), "--map", str(tmp / "map.json"), "--as", "wave_fbx"]
code, out = run(args)
if code != 0:  # the importer made more than one action: the refusal lists them, take the wave
    listed = re.search(r"name one with --action \((.*)\)", out)
    assert listed, out[-1500:]
    pick = [n for n in listed.group(1).split(", ") if "wave" in n]
    assert len(pick) == 1, listed.group(1)
    code, out = run(args + ["--action", pick[0]])
assert code == 0, out[-1500:]
bpy.ops.wm.read_factory_settings(use_empty=True)
ref, back = make_biped("Ref"), make_biped("Back")
write(ref, "wave", load_gesture("biped", "wave"))
g = load_gesture("biped", "wave_fbx", tmp)
assert g.keys[-1].frame == 49, g.keys[-1].frame
write(back, "wave_fbx", g)
worst = max((tail_at(ref, "wave", f, h) - tail_at(back, "wave_fbx", f, h)).length for f in FRAMES for h in HANDS)
assert worst < 0.01, worst

# ---- BVH: a T-pose skeleton 170 units tall at 30 fps. Over 15 frames the left arm lifts 60 degrees, the left
# leg swings 30 degrees forward and the hips rise 10 units.
JOINTS = ["Spine", "Head", "LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm", "RightHand",
          "LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot"]
ROT = "CHANNELS 3 Zrotation Xrotation Yrotation"


def joint(kind, name, offset, *children):
    """One joint as BVH lines: its offset, its channels, then its children (or an End Site)."""
    chans = "CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation" if kind == "ROOT" else ROT
    return [f"{kind} {name}", "{", f"OFFSET {offset}", chans, *[line for c in children for line in c], "}"]


def end(offset):
    return ["End Site", "{", f"OFFSET {offset}", "}"]


def limb(a, b, c, o1, o2, o3, tip):
    return joint("JOINT", a, o1, joint("JOINT", b, o2, joint("JOINT", c, o3, end(tip))))


tree = joint("ROOT", "Hips", "0 90 0",
             joint("JOINT", "Spine", "0 10 0",
                   joint("JOINT", "Head", "0 50 0", end("0 20 0")),
                   limb("LeftArm", "LeftForeArm", "LeftHand", "18 45 0", "28 0 0", "26 0 0", "10 0 0"),
                   limb("RightArm", "RightForeArm", "RightHand", "-18 45 0", "-28 0 0", "-26 0 0", "-10 0 0")),
             limb("LeftUpLeg", "LeftLeg", "LeftFoot", "9 0 0", "0 -45 0", "0 -42 0", "0 0 12"),
             limb("RightUpLeg", "RightLeg", "RightFoot", "-9 0 0", "0 -45 0", "0 -42 0", "0 0 12"))
bvh = "HIERARCHY\n" + "\n".join(tree) + "\nMOTION\nFrames: 16\nFrame Time: 0.0333333\n"
for i in range(16):
    t = i / 15
    rot = {j: (0.0, 0.0, 0.0) for j in JOINTS}
    rot["LeftArm"] = (60 * t, 0.0, 0.0)          # about +Z: the arm, along +X, lifts toward +Y (up)
    rot["LeftUpLeg"] = (0.0, -30 * t, 0.0)       # about +X: the leg, along -Y, swings toward +Z (forward)
    row = [0.0, 90 + 10 * t, 0.0, 0.0, 0.0, 0.0] + [v for j in JOINTS for v in rot[j]]
    bvh += " ".join(f"{v:.4f}" for v in row) + "\n"
(tmp / "lift.bvh").write_text(bvh)
(tmp / "bvh_map.json").write_text(json.dumps({
    "root": "Hips", "torso": "Spine", "head": "Head",
    "shoulder.L": "LeftArm", "elbow.L": "LeftForeArm", "hand.L": "LeftHand",
    "shoulder.R": "RightArm", "elbow.R": "RightForeArm", "hand.R": "RightHand",
    "leg.L": "LeftUpLeg", "knee.L": "LeftLeg", "foot.L": "LeftFoot",
    "leg.R": "RightUpLeg", "knee.R": "RightLeg", "foot.R": "RightFoot"}))
# a file the importer chokes on is answered in one line
(tmp / "bad.bvh").write_text(bvh.replace("\n{", " {"))
code, out = run(["--source", str(tmp / "bad.bvh"), "--map", str(tmp / "bvh_map.json"), "--as", "bad"])
# (Blender prints its importer's own traceback; ours must not add one, and must say what was wrong)
assert code != 0 and "[gestures] cannot transfer: cannot read bad.bvh: ValueError" in out and 'transfer.py", line' not in out, out[-1500:]
code, out = run(["--source", str(tmp / "lift.bvh"), "--map", str(tmp / "bvh_map.json"), "--as", "lift"])
assert code == 0, out[-1500:]
g = load_gesture("biped", "lift", tmp)
assert g.fps == 24 and g.keys[-1].frame == 13, g.keys[-1].frame           # 15 intervals at 30 fps are 12 at 24
assert abs(g.keys[-1].root[2] - 10 / 167) < 0.004 and abs(g.keys[-1].root[0]) < 0.002 and abs(g.keys[-1].root[1]) < 0.002, g.keys[-1].root
bpy.ops.wm.read_factory_settings(use_empty=True)
man = make_biped("Man")                  # arms down at rest: the T-pose and the lift both have to come from the gesture
write(man, "lift", g)


def bone_dir(bone, frame):
    man.animation_data.action = bpy.data.actions["lift"]
    bpy.context.scene.frame_set(frame)
    pb = man.pose.bones[bone]
    return (pb.tail - pb.head).normalized()


def off(v, want):
    return math.degrees(v.angle(want))


up60 = (math.cos(math.radians(60)), 0.0, math.sin(math.radians(60)))
assert off(bone_dir("shoulder.L", 1), (1, 0, 0)) < 2 and off(bone_dir("shoulder.R", 1), (-1, 0, 0)) < 2    # the source's T-pose
assert off(bone_dir("shoulder.L", 13), up60) < 2, tuple(bone_dir("shoulder.L", 13))                       # the character's left arm, up
assert off(bone_dir("shoulder.R", 13), (-1, 0, 0)) < 2
swing = math.degrees(bone_dir("leg.L", 13).angle(bone_dir("leg.L", 1)))
assert abs(swing - 30) < 2 and bone_dir("leg.L", 13).y < bone_dir("leg.L", 1).y - 0.3, (swing, tuple(bone_dir("leg.L", 13)))  # forward is -Y
assert off(bone_dir("leg.R", 13), bone_dir("leg.R", 1)) < 1
print("bl_formats ok")
