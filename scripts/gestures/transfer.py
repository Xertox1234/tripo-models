"""Bring motion from another skeleton into the gesture library.

  Blender -b --factory-startup --python-exit-code 1 -P scripts/gestures/transfer.py -- \
      --source <file.fbx|.glb|.gltf|.bvh|.blend> --map <map.json> --body biped --as <gesture> \
      [--action NAME] [--rig NAME] [--loop] [--trim A:B] [--fps N] [--library DIR] [--force]

map.json gives, for each role of the body type, the source bone that plays it (a list for a chain):
{"root": "Hips", "torso": "Spine", "shoulder.L": "LeftArm", ...}. Source bones the map leaves out are
ignored; their motion is carried by their mapped children. The source may have any bone names, bone
rolls, rest pose, size and frame rate; the stored gesture is at 24 fps, in turns relative to the body
type's reference pose and root movement in fractions of height. Apply it with apply.py like any other.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestures.build import FPS, find_rig, make_context  # noqa: E402
from gestures.extract import gesture_from_samples, sample_turns  # noqa: E402
from gestures.schema import Body, Gesture, Profile, SchemaError, check_new, load_body, save_gesture  # noqa: E402

LOOP_BLEND = 6  # frames at the end eased back to the first pose


def transfer_action(src_rig: bpy.types.Object, action: bpy.types.Action, body: Body,
                    bone_map: dict[str, str | list[str]], name: str, loop: bool = False,
                    trim: tuple[int, int] | None = None, src_fps: float | None = None,
                    tolerance_deg: float = 0.25) -> Gesture:
    """The action on src_rig as a sampled library gesture for `body`. bone_map: role -> source bone(s)."""
    scene = bpy.context.scene
    assert scene is not None
    known = set(body.sided_roles())
    for role in bone_map:
        if role not in known:
            raise SchemaError(f"the map names unknown role {role!r} for body type {body.name}")
    bones = {role: [b] if isinstance(b, str) else list(b) for role, b in bone_map.items()}
    profile = Profile(src_rig.name, body.name, src_rig.name, bones, {})
    ctx = make_context(src_rig, profile, lean=False)
    roles = ctx.roles
    fps = src_fps or scene.render.fps / scene.render.fps_base
    a0, a1 = int(action.frame_range[0]), int(action.frame_range[1])
    f0, f1 = trim if trim is not None else (a0, a1)
    if f1 <= f0:
        raise SchemaError(f"nothing to transfer: frames {f0} to {f1}")
    if f0 < a0 or f1 > a1:
        raise SchemaError(f"trim {f0}:{f1} is outside action {action.name!r}, which runs from frame {a0} to {a1}")
    n = max(1, round((f1 - f0) * FPS / fps))
    # evenly from the first frame to the last: a length that is not a whole number of 24 fps frames is
    # stretched or squeezed by under half a frame, not cut short
    frames = [f0 + (f1 - f0) * i / n for i in range(n + 1)]
    turns, moves = sample_turns(src_rig, action, roles, frames)
    if loop:
        # spread the gap between the last pose and the first over the last frames; a motion that
        # already loops has no gap and is left as it is
        k = min(LOOP_BLEND, n)
        gap = {b: q.inverted() @ turns[0][b] for b, q in turns[n].items()}
        gap_move = moves[0] - moves[n]
        for j in range(1, k + 1):
            i = n - k + j
            w = j / k
            turns[i] = {b: q @ Quaternion().slerp(gap[b], w) for b, q in turns[i].items()}
            moves[i] = moves[i] + gap_move * w
    g = gesture_from_samples(name, ctx, turns, moves, tolerance_deg, loop)
    if loop:
        g.keys[-1].turns = dict(g.keys[0].turns or {})
        g.keys[-1].root = g.keys[0].root
    return g


def _open(source: Path) -> None:
    if not source.exists():
        raise SchemaError(f"no such file: {source}")
    ext, path = source.suffix.lower(), str(source.resolve())
    try:
        _import(ext, path, source)
    except SchemaError:
        raise
    except Exception as e:  # a failed bpy.ops import raises RuntimeError; the BVH reader, whatever it tripped on
        lines = [ln.strip() for ln in str(e).splitlines() if ln.strip() and not ln.startswith("Location:")]
        last = lines[-1] if lines else type(e).__name__
        raise SchemaError(f"cannot read {source.name}: {last}") from e


def _import(ext: str, path: str, source: Path) -> None:
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".bvh":
        bpy.ops.import_anim.bvh(filepath=path, update_scene_fps=True, update_scene_duration=True)
    else:
        raise SchemaError(f"cannot read {source.name}: expected .fbx, .glb, .gltf, .bvh or .blend")


def main() -> None:
    ap = argparse.ArgumentParser(prog="transfer.py")
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--map", required=True, type=Path)
    ap.add_argument("--body", required=True)
    ap.add_argument("--as", dest="name", required=True)
    ap.add_argument("--action", default=None, help="needed when the file has more than one action")
    ap.add_argument("--rig", default=None)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--trim", default=None, help="A:B, source frames")
    ap.add_argument("--fps", type=float, default=None, help="the source's frame rate, if the file does not set it")
    ap.add_argument("--library", type=Path, default=None)
    ap.add_argument("--force", action="store_true", help="replace a library gesture of the same name")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    try:
        body = load_body(args.body)
        check_new(body.name, args.name, args.library, args.force)
        _open(args.source)
        rig = find_rig(args.rig)
        found = sorted(a.name for a in bpy.data.actions)
        if args.action:
            action = bpy.data.actions.get(args.action)
            if action is None:
                raise SchemaError(f"no action named {args.action!r} (found: {', '.join(found) or 'none'})")
        elif len(found) == 1:
            action = bpy.data.actions[0]
        elif found:
            raise SchemaError(f"the file has {len(found)} actions: name one with --action ({', '.join(found)})")
        else:
            raise SchemaError(f"{args.source.name} has no animation")
        if not args.map.exists():
            raise SchemaError(f"no such file: {args.map}")
        trim = None
        if args.trim:
            try:
                a, b = args.trim.split(":")
                trim = (int(a), int(b))
            except ValueError:
                raise SchemaError(f"--trim takes two frame numbers as A:B, got {args.trim!r}") from None
        try:
            bone_map = json.loads(args.map.read_text())
        except ValueError as e:
            raise SchemaError(f"{args.map}: not valid JSON ({e})") from e
        if not isinstance(bone_map, dict):
            raise SchemaError(f"{args.map}: expected an object of role: bone name(s)")
        gesture = transfer_action(rig, action, body, bone_map, args.name, args.loop, trim, args.fps)
    except SchemaError as e:
        print(f"[gestures] cannot transfer: {e}")
        sys.exit(1)
    path = save_gesture(gesture, args.library)
    print(f"[gestures] {args.name}: {len(gesture.keys)} keys over {gesture.keys[-1].frame} frames at {FPS} fps, "
          f"from {action.name} on {rig.name} ({len(rig.pose.bones) if rig.pose else 0} bones) -> {path}")


if __name__ == "__main__" and "--" in sys.argv:
    main()
