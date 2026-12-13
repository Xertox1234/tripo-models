"""Store one of a rig's clips in the gesture library.

  Blender -b <clips.blend> --factory-startup --python-exit-code 1 -P scripts/gestures/extract_cli.py -- \
      --profile characters/<name>/gestures.json --action <clip> --as <gesture> [--loop] [--library DIR] [--force]

Writes scripts/gestures/library/<body>/<gesture>.json as a sampled gesture (--force to replace one that is
there). The .blend is not changed.
"""
import argparse
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gestures.build import find_rig, make_context  # noqa: E402
from gestures.extract import extract_action  # noqa: E402
from gestures.schema import SchemaError, check_new, load_profile, save_gesture  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(prog="extract_cli.py")
    ap.add_argument("--profile", required=True, type=Path)
    ap.add_argument("--action", required=True)
    ap.add_argument("--as", dest="name", required=True)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--library", type=Path, default=None)
    ap.add_argument("--force", action="store_true", help="replace a library gesture of the same name")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    try:
        profile = load_profile(args.profile)
        check_new(profile.body, args.name, args.library, args.force)
        rig = find_rig(profile.rig)
        action = bpy.data.actions.get(args.action)
        if action is None:
            raise SchemaError(f"no action named {args.action!r} (found: {', '.join(sorted(a.name for a in bpy.data.actions))})")
        gesture = extract_action(rig, action, args.name, make_context(rig, profile), loop=args.loop)
    except SchemaError as e:
        print(f"[gestures] cannot extract: {e}")
        sys.exit(1)
    path = save_gesture(gesture, args.library)
    print(f"[gestures] {args.name}: {len(gesture.keys)} keys over {gesture.keys[-1].frame} frames -> {path}")


main()
