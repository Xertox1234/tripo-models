"""Compare two pose dumps (dump.py): the worst rotation and position difference per clip.

  python scripts/gestures/compare.py A.json B.json [--deg 1] [--mm 1] [--clips idle,wave]

A is the reference. Exits 1 if any clip differs by more than the limits, or B lacks a clip, frame or
bone that A has. Positions are taken to be in metres.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


def turn_between(a: list[float], b: list[float]) -> float:
    """Degrees between two rotations given as [w, x, y, z]. Uses atan2 on the relative rotation: acos of
    the dot product loses a tenth of a degree to rounding when the two are nearly equal."""
    w = sum(x * y for x, y in zip(a, b))
    x = a[0] * b[1] - a[1] * b[0] - a[2] * b[3] + a[3] * b[2]
    y = a[0] * b[2] + a[1] * b[3] - a[2] * b[0] - a[3] * b[1]
    z = a[0] * b[3] - a[1] * b[2] + a[2] * b[1] - a[3] * b[0]
    return math.degrees(2 * math.atan2(math.sqrt(x * x + y * y + z * z), abs(w)))


def compare(a: dict, b: dict, clips: list[str] | None = None) -> dict[str, dict[str, float]]:
    """{clip: {"deg": worst angle, "mm": worst distance}}. KeyError names anything B lacks."""
    out: dict[str, dict[str, float]] = {}
    for clip in clips if clips is not None else list(a):
        if clip not in a or clip not in b:
            raise KeyError(f"clip {clip} is missing")
        deg = mm = 0.0
        for frame, pose in a[clip].items():
            if frame not in b[clip]:
                raise KeyError(f"clip {clip}: frame {frame} is missing")
            other = b[clip][frame]
            for bone, q in pose["turn"].items():
                if bone not in other["turn"]:
                    raise KeyError(f"clip {clip}: bone {bone} is missing")
                deg = max(deg, turn_between(q, other["turn"][bone]))
            for bone, p in pose["loc"].items():
                if bone not in other["loc"]:
                    raise KeyError(f"clip {clip}: bone {bone} has no position")
                mm = max(mm, 1000 * math.dist(p, other["loc"][bone]))
        out[clip] = {"deg": deg, "mm": mm}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(prog="compare.py")
    ap.add_argument("a", type=Path)
    ap.add_argument("b", type=Path)
    ap.add_argument("--deg", type=float, default=1.0)
    ap.add_argument("--mm", type=float, default=1.0)
    ap.add_argument("--clips", default="")
    args = ap.parse_args()
    a, b = json.loads(args.a.read_text()), json.loads(args.b.read_text())
    failed = 0
    for clip in [c for c in args.clips.split(",") if c] or list(a):
        try:
            w = compare(a, b, [clip])[clip]
        except KeyError as e:
            print(f"FAIL {clip}: {e.args[0]}")
            failed += 1
            continue
        ok = w["deg"] <= args.deg and w["mm"] <= args.mm
        failed += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {clip}: worst turn {w['deg']:.3f} deg, worst position {w['mm']:.3f} mm")
    print(f"{failed} clip(s) outside {args.deg} deg / {args.mm} mm" if failed else "all clips match")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
