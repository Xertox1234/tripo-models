"""A check of the library that does not go through extract: play a character's gestures on a rig built
differently, and compare where the bones point with the character's own approved clips.

  Blender -b <approved clips.blend> --factory-startup --python-exit-code 1 -P tests/gestures/proof_other_rig.py -- \
      --profile characters/orb/gestures.json [--deg 1] [--between 10]

Most of Orb's gestures were read out of his clips by this engine, so rebuilding them on Orb only shows
that reading and writing undo each other. Here the same gestures go onto a test biped with a T-pose
rest, rolled bones and another height, whose corrections are worked out from its bones (Orb's are
written in his profile). Measured from plain bone positions, at every frame:
  - arms (shoulder, elbow, hand): the direction each bone points in the scene;
  - torso, head, legs: how far each bone is turned from its own rest pose;
  - root: where it is, as a fraction of height.
The scene is not saved.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigs import make_biped, profile_for  # noqa: E402
from gestures.build import apply_profile, clip_actions, find_rig  # noqa: E402
from gestures.rigmath import rig_height  # noqa: E402
from gestures.schema import load_gesture, load_profile  # noqa: E402

ARMS = [f"{r}.{s}" for r in ("shoulder", "elbow", "hand") for s in "LR"]
BODY = ["torso", "head"] + [f"{r}.{s}" for r in ("leg", "knee") for s in "LR"]


def record(rig, bones, clips):
    """Per clip and frame: arm directions, body turns from rest, root position over height."""
    out = {}
    height = rig_height(rig)
    world = rig.matrix_world.to_3x3().normalized()
    rest_root = rig.data.bones[bones["root"]].head_local.copy()
    for clip in clips:
        action = bpy.data.actions[clip]
        rig.animation_data.action = action
        frames = {}
        for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
            bpy.context.scene.frame_set(f)
            pose = rig.pose.bones
            row = {r: (world @ (pose[bones[r]].tail - pose[bones[r]].head)).normalized() for r in ARMS}
            for r in BODY:
                b = bones[r]
                row[r] = (world @ pose[b].matrix.to_3x3().normalized() @ rig.data.bones[b].matrix_local.to_3x3().inverted()
                          @ world.inverted()).to_quaternion()
            row["root"] = world @ (pose[bones["root"]].matrix.translation - rest_root) / height
            frames[f] = row
        out[clip] = frames
    return out


ap = argparse.ArgumentParser(prog="proof_other_rig.py")
ap.add_argument("--profile", required=True, type=Path)
ap.add_argument("--deg", type=float, default=1.0)
ap.add_argument("--between", type=float, default=10.0, help="for authored gestures, between their keys")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
profile = load_profile(args.profile)
assert profile.body == "biped", "this check has a test rig for bipeds only"
own = find_rig(profile.rig)
clips = [c for c in profile.clips if c in clip_actions(own)]
assert clips, "the file has none of the profile's clips"
want = record(own, {r: b[0] for r, b in profile.bones.items()}, clips)

probe = make_biped("Probe", roll_deg=40, arms="tpose", height=1.7)
apply_profile(probe, profile_for(probe, clips=dict(profile.clips), overrides=profile.overrides), only=clips)
got = record(probe, {r: r for r in ARMS + BODY + ["root"]}, clips)

fails = 0
for clip in clips:
    gesture = load_gesture(profile.body, profile.clips[clip])
    at_keys = {k.frame for k in gesture.keys} if gesture.kind == "authored" else None
    worst, where, worst_root, between = 0.0, "", 0.0, 0.0
    assert set(want[clip]) == set(got[clip]), f"{clip}: frames differ"
    for f, row in want[clip].items():
        for r in ARMS + BODY:
            if r in ARMS:
                a = math.degrees(row[r].angle(got[clip][f][r]))
            else:
                a = math.degrees(row[r].rotation_difference(got[clip][f][r]).angle)
                a = min(a, 360 - a)
            if at_keys is not None and f not in at_keys:
                between = max(between, a)
            elif a > worst:
                worst, where = a, f"{r} at frame {f}"
        worst_root = max(worst_root, (row["root"] - got[clip][f]["root"]).length)
    ok = worst <= args.deg and worst_root <= 0.005 and between <= args.between
    fails += not ok
    note = f"; between its keys {between:.2f} deg" if at_keys is not None else ""
    print(f"{'ok  ' if ok else 'FAIL'} {clip}: worst {worst:.2f} deg ({where}), root {worst_root * 100:.2f}% of height{note}")
print("other rig: all clips match" if not fails else f"other rig: {fails} clip(s) differ")
sys.exit(1 if fails else 0)
