"""Preview strips for a character's clips: 6 frames per clip, a front row and a three-quarter row.

Run (sandbox off, it renders):
  Blender -b --factory-startup <clips.blend> -P scripts/gestures/preview.py -- <out dir> [--rig NAME] [clip ...]
Writes <out dir>/<clip>.png. Each frame is stamped with the clip name and frame number. With no clip
names, every clip on the rig's NLA tracks is drawn. The camera is framed from the character's size.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestures.build import find_rig  # noqa: E402
from gestures.schema import SchemaError  # noqa: E402

SIZE = 420
FRAMES = 6


def bounds(rig: bpy.types.Object) -> tuple[Vector, Vector]:
    """World-space box around the character: its meshes, or its bones when it has none."""
    points: list[Vector] = []
    scene = bpy.context.scene
    assert scene is not None
    for obj in scene.objects:
        if obj.type == "MESH" and not obj.hide_render:
            points += [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not points:
        arm = rig.data
        assert isinstance(arm, bpy.types.Armature)
        points = [rig.matrix_world @ p for b in arm.bones for p in (b.head_local, b.tail_local)]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    return lo, hi


def main() -> None:
    ap = argparse.ArgumentParser(prog="preview.py")
    ap.add_argument("out", type=Path)
    ap.add_argument("--rig", default=None)
    ap.add_argument("clips", nargs="*")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    try:
        rig = find_rig(args.rig)
    except SchemaError as e:
        print(f"[preview] cannot preview: {e}")
        sys.exit(1)
    anim = rig.animation_data
    names = args.clips or ([t.name for t in anim.nla_tracks] if anim is not None else [])
    missing = [n for n in names if n not in bpy.data.actions]
    if anim is None or not names or missing:
        print(f"[preview] cannot preview: {'no such clip: ' + ', '.join(missing) if missing else 'the rig has no clips'}")
        sys.exit(1)
    args.out.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    assert scene is not None
    r = scene.render
    r.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    r.resolution_x = r.resolution_y = SIZE
    world = bpy.data.worlds.new("preview_world")
    world.color = (0.8, 0.81, 0.83)
    scene.world = world
    r.use_stamp = True
    for attr in dir(r):
        if attr.startswith("use_stamp_") and attr not in ("use_stamp_note", "use_stamp_labels"):
            try:
                setattr(r, attr, False)
            except (AttributeError, TypeError):
                pass
    r.use_stamp_note = True
    r.use_stamp_labels = False
    r.stamp_font_size = 18
    r.stamp_background = (0.15, 0.15, 0.17, 1.0)

    lo, hi = bounds(rig)
    size = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
    target = (lo + hi) / 2
    cam_data = bpy.data.cameras.new("preview_cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = size * 1.6  # room for a hop and raised arms
    cam_data.clip_end = size * 20
    cam = bpy.data.objects.new("preview_cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    views = {"front": Vector((0, -3.3, 0.1)) * size, "threeq": Vector((2.5, -2.5, 0.9)) * size}

    tmp = args.out / "_frame.png"
    before = anim.action
    for name in names:
        action = bpy.data.actions[name]
        anim.action = action
        f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
        frames = [round(f0 + (f1 - f0) * i / (FRAMES - 1)) for i in range(FRAMES)]
        rows = []
        for offset in views.values():
            cam.location = target + offset
            cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
            tiles = []
            for f in frames:
                scene.frame_set(f)
                r.stamp_note_text = f"{name}  f{f}"
                r.filepath = str(tmp)
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(str(tmp), check_existing=False)
                a = np.empty(SIZE * SIZE * 4, dtype=np.float32)
                img.pixels.foreach_get(a)
                bpy.data.images.remove(img)
                tiles.append(a.reshape(SIZE, SIZE, 4))
            rows.append(np.concatenate(tiles, axis=1))
        sheet = np.concatenate(rows[::-1], axis=0)  # pixel rows go bottom-up: front row on top
        h, w = sheet.shape[:2]
        out = bpy.data.images.new(f"strip_{name}", w, h)
        out.pixels.foreach_set(sheet.ravel())
        out.filepath_raw = str(args.out / f"{name}.png")
        out.file_format = "PNG"
        out.save()
        print(f"[preview] {name}: frames {frames}")
    anim.action = before
    tmp.unlink(missing_ok=True)


if __name__ == "__main__" and "--" in sys.argv:
    main()
