"""Clip template biped_stocky: calm, measured coach; big head, short legs, hops from hips and root; part turn (38 deg) for turn_point_up; ear bones.

Written for Alto2 (rig height in REF_HEIGHT); poses are world-axis turns and arm directions, so they
carry to another rig with the same bone names; root offsets scale with height (loc()), arm rest
directions and leg lengths come from the rig. Ported verbatim from alto2/work/make_clips.py (2026-12-13).
Standard clips: idle, wave, think, point, nod, happy_hop, turn_point_up. Extras: sit_listen, cheer, stretch_yawn.
"""
from __future__ import annotations

from typing import Any

from cliplib import Key, Loc, Pose  # noqa: F401  (annotations)

REF_HEIGHT = 1.0
# head bone length and arm length (upper arm + forearm + hand) as fractions of rig height
PROPORTIONS = {"head": 0.27, "arm": 0.405}
MODE = "world"
STANDARD = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]


def build(P: Any) -> dict[str, Any]:
    t, arm, arms, squat, merge, loc = P.t, P.arm, P.arms, P.squat, P.merge, P.loc
    X, Y, Z = P.X, P.Y, P.Z

    def add(lc, dz):
        return (lc[0], lc[1], lc[2] + dz)

    O: Loc = (0.0, 0.0, 0.0)
    REST: Pose = {}
    HANG = ((0.57, -0.11, -0.81), (0.20, -0.44, -0.88))  # relaxed arms: the new body's rest pose

    # ---- standard clips ----
    breath_in = merge({"chest": t((X, -2.0)), "spine": t((X, -1.0)), "head": t((X, 1.5))},
                      arms((0.62, -0.10, -0.78), (0.28, -0.40, -0.87)), {"ear.L": t((Y, 3)), "ear.R": t((Y, -3))})
    look_l = merge({"head": t((Z, 12), (Y, 4)), "neck": t((Z, 4)), "chest": t((Z, 2))})
    look_r = merge({"head": t((Z, -9), (Y, -3), (X, 3)), "neck": t((Z, -3))})
    breath_out = merge({"chest": t((X, 1.0)), "head": t((X, -1.0), (Z, 2))},
                       arms((0.58, -0.12, -0.81), (0.22, -0.44, -0.87)))

    wave_base = merge({"chest": t((Y, -3)), "head": t((Y, -6), (Z, 4)), "shoulder.L": t((Y, -8))},
                      arm("R", *HANG))
    wave_up = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (0.30, -0.15, 0.94)))
    wave_a = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (-0.05, -0.15, 1.0), (-0.25, -0.15, 0.95)))
    wave_b = merge(wave_base, arm("L", (0.75, -0.10, 0.65), (0.62, -0.15, 0.77), (0.80, -0.15, 0.58)))

    think = merge({"head": t((Y, 9), (X, -5), (Z, -6)), "chest": t((X, -2)), "shoulder.R": t((Y, 6)),
                   "ear.L": t((Y, 6))},
                  arm("R", (-0.16, -0.91, -0.37), (-0.60, -0.13, 0.80), (-0.35, -0.30, 0.88)),
                  arm("L", (0.45, -0.30, -0.84), (0.05, -0.75, -0.66)))
    think_b = merge(think, {"head": t((Y, 11), (X, -7), (Z, -8))})

    point = merge({"chest": t((Z, 7)), "spine": t((Z, 4)), "head": t((Z, 22), (X, 2)), "shoulder.L": t((Y, -5))},
                  arm("L", (1.0, -0.18, 0.02), (1.0, -0.22, 0.06), (1.0, -0.20, 0.10)), arm("R", *HANG))
    point_b = merge(point, arm("L", (1.0, -0.18, 0.08), (1.0, -0.22, 0.10), (1.0, -0.20, 0.02)))

    nod_down: Pose = {"head": t((X, 15)), "neck": t((X, 6)), "chest": t((X, 2))}
    nod_up: Pose = {"head": t((X, -5)), "neck": t((X, -2))}

    sq_small, SQ_SMALL = squat(22)
    sq_deep, SQ_DEEP = squat(34)
    crouch = merge(sq_deep, {"spine": t((X, 7)), "chest": t((X, 5)), "head": t((X, -6))},
                   arms((0.45, 0.35, -0.82), (0.40, 0.10, -0.91)))
    leap = merge({"spine": t((X, -4)), "chest": t((X, -5)), "head": t((X, -8)),
                  "thigh.L": t((X, 8)), "thigh.R": t((X, 8)), "foot.L": t((X, 22)), "foot.R": t((X, 22)),
                  "ear.L": t((Y, -8)), "ear.R": t((Y, 8))},
                 arms((0.62, -0.10, 0.78), (0.42, -0.12, 0.90)))
    land = merge(sq_small, {"spine": t((X, 4)), "head": t((X, 3))}, arms((0.78, -0.08, -0.32), (0.80, -0.25, -0.05)))

    # A part turn only (38 deg to his left), pointing with the left arm held up and out. Tried and
    # dropped: a 65 deg turn hid the left arm behind the head (Orb had the same problem), and the
    # right arm, being toward the camera, covered the face.
    turn_half = merge({"root": t((Z, 20)), "head": t((Z, 8))})
    point_up = merge({"root": t((Z, 38)), "chest": t((X, -5)), "neck": t((X, -6)), "head": t((X, -16), (Z, 10)),
                      "shoulder.L": t((Y, -10))},
                     arm("L", (0.62, -0.25, 0.74), (0.36, -0.30, 0.88), (0.28, -0.36, 0.89)), arm("R", *HANG))
    point_up_b = merge(point_up, arm("L", (0.62, -0.25, 0.74), (0.32, -0.36, 0.88), (0.22, -0.46, 0.86)))

    # ---- extras ----
    # Sit on the haunches: the root drops until the seat is on the floor and the short legs swing
    # forward to lie along it; the paws rest on the belly.
    SIT: Loc = loc(0.0, 0.03, -0.135)
    sit_legs: Pose = {}
    for _s, _m in (("L", 1.0), ("R", -1.0)):
        sit_legs[f"thigh.{_s}"] = t((X, -78), (Z, -14 * _m))
        sit_legs[f"shin.{_s}"] = t((X, 6))
        sit_legs[f"foot.{_s}"] = t((X, 12))
    sit = merge(sit_legs, {"spine": t((X, -5)), "chest": t((X, 3)), "head": t((X, 2))},
                arms((0.42, -0.45, -0.79), (-0.15, -0.80, -0.58), (-0.35, -0.75, -0.55)))
    listen_a = merge(sit, {"head": t((Y, 12), (Z, -8), (X, 2)), "ear.L": t((Y, 10)), "chest": t((X, 3), (Z, -3))})
    listen_b = merge(sit, {"head": t((Y, 14), (Z, -10), (X, 5)), "ear.L": t((Y, 14)), "chest": t((X, 3), (Z, -3))})

    cheer_up = merge({"chest": t((X, -5)), "head": t((X, -8)), "shoulder.L": t((Y, -8)), "shoulder.R": t((Y, 8))},
                     arms((0.62, -0.10, 0.78), (0.35, -0.12, 0.93)))
    cheer_l = merge(cheer_up, {"spine": t((Y, 6)), "chest": t((X, -5), (Y, 6)), "head": t((X, -8), (Y, 5))},
                    arms((0.62, -0.10, 0.78), (0.55, -0.12, 0.83)))
    cheer_r = merge(cheer_up, {"spine": t((Y, -6)), "chest": t((X, -5), (Y, -6)), "head": t((X, -8), (Y, -5))},
                    arms((0.62, -0.10, 0.78), (0.12, -0.12, 0.99)))
    cheer_dip = merge(sq_small, {"head": t((X, 4))}, arms((0.80, -0.20, 0.30), (0.50, -0.45, 0.74)))

    stretch_gather = merge({"chest": t((X, 4)), "head": t((X, 8))}, arms((0.55, -0.55, -0.62), (-0.10, -0.75, 0.10)))
    stretch_wide = merge({"spine": t((X, -5)), "chest": t((X, -8)), "neck": t((X, -6)), "head": t((X, -14)),
                          "shoulder.L": t((Y, -10)), "shoulder.R": t((Y, 10)),
                          "ear.L": t((Y, -10)), "ear.R": t((Y, 10))},
                         arms((0.80, 0.12, 0.58), (0.72, 0.15, 0.68), (0.85, 0.10, 0.50)))
    stretch_peak = merge(stretch_wide, {"head": t((X, -18), (Y, 4))},
                         arms((0.72, 0.15, 0.68), (0.60, 0.18, 0.78), (0.80, 0.12, 0.58)))
    stretch_settle = merge({"chest": t((X, 3)), "head": t((X, 6), (Y, -3))}, arms(*HANG))

    CLIPS: dict[str, list[Key]] = {
        "idle": [(1, REST, O), (25, breath_in, loc(0, 0, 0.004)), (49, REST, O), (73, breath_out, loc(0, 0, -0.002)),
                 (97, REST, O), (121, merge(breath_in, look_l), loc(0, 0, 0.004)), (145, look_l, O),
                 (169, merge(breath_out, look_r), loc(0, 0, -0.002)), (193, REST, O)],
        "wave": [(1, REST, O), (14, wave_up, O), (23, wave_a, O), (32, wave_b, O), (41, wave_a, O),
                 (50, wave_b, O), (60, wave_up, O), (74, REST, O)],
        "think": [(1, REST, O), (18, think, O), (44, think_b, O), (68, think, O), (86, REST, O)],
        "point": [(1, REST, O), (16, point, O), (32, point_b, O), (48, point, O), (66, REST, O)],
        "nod": [(1, REST, O), (10, nod_down, O), (19, nod_up, O), (28, nod_down, O), (38, REST, O)],
        "happy_hop": [(1, REST, O), (9, crouch, SQ_DEEP), (15, leap, loc(0, 0, 0.085)), (19, leap, loc(0, 0, 0.10)),
                      (25, land, SQ_SMALL), (34, REST, O), (42, REST, O)],
        "turn_point_up": [(1, REST, O), (14, turn_half, O), (28, point_up, O), (42, point_up_b, O),
                          (56, point_up, O), (70, turn_half, O), (84, REST, O)],
        "sit_listen": [(1, REST, O), (10, sq_small, SQ_SMALL), (24, sit, SIT), (40, listen_a, SIT),
                       (64, listen_b, SIT), (82, sit, SIT), (94, sq_small, SQ_SMALL), (104, REST, O)],
        "cheer": [(1, REST, O), (7, cheer_dip, SQ_SMALL), (14, cheer_up, loc(0, 0, 0.02)), (21, cheer_l, O),
                  (28, cheer_r, loc(0, 0, 0.015)), (35, cheer_l, O), (42, cheer_r, loc(0, 0, 0.015)),
                  (50, cheer_up, O), (64, REST, O)],
        "stretch_yawn": [(1, REST, O), (16, stretch_gather, O), (40, stretch_wide, loc(0, 0, 0.006)),
                         (64, stretch_peak, loc(0, 0, 0.008)), (84, stretch_settle, O), (104, REST, O)],
    }
    # sit_listen swings the short legs forward to lie along the floor: the feet move on purpose
    return {"clips": CLIPS, "moves_feet": ["sit_listen"]}
