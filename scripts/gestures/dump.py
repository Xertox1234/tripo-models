"""Write every clip's pose at every frame to JSON, for comparing two builds of a character.

  Blender -b <clips.blend> --factory-startup --python-exit-code 1 -P scripts/gestures/dump.py -- --out FILE [--rig NAME]

{clip: {frame: {"turn": {bone: [w, x, y, z]}, "loc": {bone: [x, y, z]}}}}: turn is how the bone is
turned from rest in armature space; loc is the position of each parentless bone. Compare two dumps
with compare.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestures.build import clip_actions, find_rig  # noqa: E402
from gestures.schema import SchemaError  # noqa: E402


def dump_rig(rig: bpy.types.Object, clips: list[str] | None = None) -> dict:
    scene = bpy.context.scene
    arm = rig.data
    assert scene is not None and rig.pose is not None and isinstance(arm, bpy.types.Armature)
    anim = rig.animation_data_create()
    before, frame_before = anim.action, scene.frame_current
    rest_inv = {b.name: b.matrix_local.to_3x3().inverted() for b in arm.bones}
    out: dict = {}
    for clip, action in clip_actions(rig).items():
        if clips is not None and clip not in clips:
            continue
        anim.action = action
        frames: dict = {}
        for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
            scene.frame_set(f)
            turn = {}
            loc = {}
            for pb in rig.pose.bones:
                q = (pb.matrix.to_3x3().normalized() @ rest_inv[pb.name]).to_quaternion()
                turn[pb.name] = [round(c, 9) for c in q]
                if pb.parent is None:
                    loc[pb.name] = [round(c, 6) for c in pb.matrix.translation]
            frames[str(f)] = {"turn": turn, "loc": loc}
        out[clip] = frames
    anim.action = before
    scene.frame_set(frame_before)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(prog="dump.py")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--rig", default=None)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    try:
        rig = find_rig(args.rig)
    except SchemaError as e:
        print(f"[gestures] cannot dump: {e}")
        sys.exit(1)
    data = dump_rig(rig)
    args.out.write_text(json.dumps(data))
    print(f"[gestures] dumped {len(data)} clips of {rig.name} -> {args.out}")


if __name__ == "__main__" and "--" in sys.argv:
    main()
