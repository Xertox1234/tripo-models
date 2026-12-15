"""Make a character's clips from the gesture library.

  Blender -b <rig.blend> --factory-startup --python-exit-code 1 -P scripts/gestures/apply.py -- \
      --profile characters/<name>/gestures.json --out <clips.blend> [--only idle,wave] [--library DIR]

Reads the profile (body type, bone map, tuning, which library gesture each clip uses), writes one
action per clip to the tutor's contract and saves the result as --out. The file opened is not changed.
"""
import argparse
import sys
from pathlib import Path

import bpy

bpy.context.preferences.filepaths.save_version = 0  # no <file>.blend1 copies when a save overwrites a file (backups: git + scripts/backup.sh)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestures.build import apply_profile, find_rig  # noqa: E402
from gestures.schema import SchemaError, load_profile  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(prog="apply.py")
    ap.add_argument("--profile", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--only", default="", help="comma-separated clip names; default all the profile's clips")
    ap.add_argument("--library", type=Path, default=None, help="a library folder other than scripts/gestures/library")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    try:
        profile = load_profile(args.profile)
        rig = find_rig(profile.rig)
        only = [c for c in args.only.split(",") if c] or None
        result = apply_profile(rig, profile, only, args.library)
    except SchemaError as e:
        print(f"[gestures] cannot apply: {e}")
        sys.exit(1)
    for clip in result.clips:
        f0, f1 = (int(v) for v in bpy.data.actions[clip].frame_range)
        print(f"[gestures] {clip}: frames {f0}-{f1}")
    if result.skipped_roles:
        print(f"[gestures] skipped roles: {', '.join(result.skipped_roles)}")
    print(f"[gestures] {len(result.clips)} clips on {rig.name}, {result.bone_count} bones")
    args.out.resolve().parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()), copy=True)
    print(f"[gestures] saved {args.out}")


main()
