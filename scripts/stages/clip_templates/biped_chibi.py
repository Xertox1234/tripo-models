"""Clip template biped_chibi: quick, bouncy youngest buddy; head about half the height, raised arms go out to the side to clear the helmet.

Written for Orb2 (rig height in REF_HEIGHT); poses are world-axis turns and arm directions, so they
carry to another rig with the same bone names; root offsets scale with height (loc()), arm rest
directions and leg lengths come from the rig. Ported verbatim from orb2/work/make_clips.py (2026-12-13).
Standard clips: idle, wave, think, point, nod, happy_hop, turn_point_up. Extras: cheer, spin, no.
"""
from __future__ import annotations

from typing import Any

from cliplib import Key, Loc, Pose  # noqa: F401  (annotations)

REF_HEIGHT = 0.95
# head bone length and arm length (upper arm + forearm + hand) as fractions of rig height
PROPORTIONS = {"head": 0.389, "arm": 0.338}
MODE = "world"
STANDARD = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]


def build(P: Any) -> dict[str, Any]:
    t, arm, arms, squat, merge, loc = P.t, P.arm, P.arms, P.squat, P.merge, P.loc
    X, Y, Z = P.X, P.Y, P.Z

    def add(lc, dz):
        return (lc[0], lc[1], lc[2] + dz)

    O: Loc = (0.0, 0.0, 0.0)
    REST: Pose = {}
    HANG = ((0.48, 0.0, -0.88), (0.52, -0.32, -0.79))  # relaxed arms: the rest pose

    # ---- standard clips ----
    breath_in = merge({"chest": t((X, -2.0)), "spine": t((X, -1.0)), "head": t((X, 2.0))},
                      arms((0.53, 0.0, -0.85), (0.58, -0.30, -0.76)))
    breath_out = merge({"chest": t((X, 1.0)), "head": t((X, -1.5), (Z, 2))},
                       arms((0.46, -0.02, -0.89), (0.48, -0.34, -0.81)))
    look_l = merge({"head": t((Z, 18), (Y, 7)), "neck": t((Z, 5)), "chest": t((Z, 2))})
    look_r = merge({"head": t((Z, -14), (Y, -6), (X, 4)), "neck": t((Z, -4))})
    tilt = merge({"head": t((Y, 12), (X, 3)), "neck": t((Y, 3))})

    wave_base = merge({"chest": t((Y, -4)), "head": t((Y, -9), (Z, 6)), "shoulder.L": t((Y, -10))},
                      arm("R", *HANG))
    wave_up = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.55, -0.25, 0.80)))
    wave_a = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.25, -0.25, 0.94), (0.05, -0.25, 0.97)))
    wave_b = merge(wave_base, arm("L", (0.95, -0.15, 0.27), (0.85, -0.25, 0.47), (0.95, -0.20, 0.25)))

    think = merge({"head": t((Y, 12), (X, -7), (Z, -8)), "chest": t((X, -2)), "shoulder.R": t((Y, 6))},
                  arm("R", (-0.20, -0.90, 0.10), (-0.62, -0.70, 0.38), (-0.30, -0.50, 0.81)),
                  arm("L", (0.40, -0.30, -0.87), (0.10, -0.75, -0.65)))
    think_b = merge(think, {"head": t((Y, 15), (X, -9), (Z, -11))})

    point = merge({"chest": t((Z, 8)), "spine": t((Z, 4)), "head": t((Z, 24), (X, 2)), "shoulder.L": t((Y, -6))},
                  arm("L", (1.0, -0.18, 0.02), (1.0, -0.22, 0.06), (1.0, -0.20, 0.10)), arm("R", *HANG))
    point_b = merge(point, arm("L", (1.0, -0.18, 0.08), (1.0, -0.22, 0.10), (1.0, -0.20, 0.02)))

    nod_down: Pose = {"head": t((X, 17)), "neck": t((X, 6)), "chest": t((X, 2))}
    nod_up: Pose = {"head": t((X, -6)), "neck": t((X, -2))}

    sq_small, SQ_SMALL = squat(24)
    sq_deep, SQ_DEEP = squat(38)
    crouch = merge(sq_deep, {"spine": t((X, 7)), "chest": t((X, 5)), "head": t((X, -6))},
                   arms((0.45, 0.35, -0.82), (0.40, 0.10, -0.91)))
    leap = merge({"spine": t((X, -4)), "chest": t((X, -5)), "head": t((X, -10)),
                  "thigh.L": t((X, 10)), "thigh.R": t((X, 10)), "foot.L": t((X, 24)), "foot.R": t((X, 24))},
                 arms((0.80, -0.10, 0.59), (0.55, -0.12, 0.83)))
    land = merge(sq_small, {"spine": t((X, 4)), "head": t((X, 4))}, arms((0.80, -0.08, -0.32), (0.80, -0.25, -0.05)))

    # A part turn (38 deg to his left), pointing up with the left arm held out to the side: a fully
    # raised arm hides behind the helmet (the old Orb had the same problem).
    turn_half = merge({"root": t((Z, 20)), "head": t((Z, 8))})
    point_up = merge({"root": t((Z, 38)), "chest": t((X, -5)), "neck": t((X, -6)), "head": t((X, -16), (Z, 10)),
                      "shoulder.L": t((Y, -10))},
                     arm("L", (0.85, -0.20, 0.48), (0.35, -0.30, 0.89), (0.25, -0.36, 0.90)), arm("R", *HANG))
    point_up_b = merge(point_up, arm("L", (0.85, -0.20, 0.48), (0.30, -0.36, 0.88), (0.18, -0.46, 0.87)))

    # ---- extras ----
    cheer_up = merge({"chest": t((X, -5)), "head": t((X, -9)), "shoulder.L": t((Y, -10)), "shoulder.R": t((Y, 10))},
                     arms((0.80, -0.10, 0.59), (0.55, -0.12, 0.83)))
    cheer_l = merge(cheer_up, {"spine": t((Y, 6)), "chest": t((X, -5), (Y, 6)), "head": t((X, -9), (Y, 7))},
                    arms((0.80, -0.10, 0.59), (0.70, -0.12, 0.70)))
    cheer_r = merge(cheer_up, {"spine": t((Y, -6)), "chest": t((X, -5), (Y, -6)), "head": t((X, -9), (Y, -7))},
                    arms((0.80, -0.10, 0.59), (0.40, -0.12, 0.91)))
    cheer_dip = merge(sq_small, {"head": t((X, 4))}, arms((0.85, -0.20, 0.30), (0.60, -0.45, 0.66)))

    # spin: a full turn on the spot with a little bounce, arms out for balance
    spin_arms = arms((0.90, 0.0, -0.44), (0.95, -0.05, -0.30))
    spin_keys: list[Key] = [(1, REST, O), (7, merge(sq_small, {"head": t((X, 3))}), SQ_SMALL)]
    for i, deg in enumerate((60, 120, 180, 240, 300, 360)):
        lift = 0.03 if i in (1, 2, 3) else 0.012
        spin_keys.append((12 + i * 5, merge(spin_arms, {"root": t((Z, deg)), "head": t((Z, -6))}), loc(0, 0, lift)))
    spin_keys += [(46, merge(sq_small, {"head": t((X, 3))}), SQ_SMALL), (56, REST, O)]

    # no: a quick, friendly head shake
    no_l = merge({"head": t((Z, 20), (X, 3)), "neck": t((Z, 6))})
    no_r = merge({"head": t((Z, -20), (X, 3)), "neck": t((Z, -6))})

    CLIPS: dict[str, list[Key]] = {
        "idle": [(1, REST, O), (25, breath_in, loc(0, 0, 0.004)), (49, REST, O), (73, breath_out, loc(0, 0, -0.002)),
                 (97, REST, O), (121, merge(breath_in, look_l), loc(0, 0, 0.004)), (145, look_l, O),
                 (169, merge(breath_out, look_r), loc(0, 0, -0.002)), (185, tilt, O), (205, REST, O)],
        "wave": [(1, REST, O), (11, wave_up, O), (19, wave_a, O), (27, wave_b, O), (35, wave_a, O),
                 (43, wave_b, O), (52, wave_up, O), (64, REST, O)],
        "think": [(1, REST, O), (16, think, O), (40, think_b, O), (62, think, O), (78, REST, O)],
        "point": [(1, REST, O), (14, point, O), (30, point_b, O), (44, point, O), (60, REST, O)],
        "nod": [(1, REST, O), (9, nod_down, O), (17, nod_up, O), (25, nod_down, O), (34, REST, O)],
        "happy_hop": [(1, REST, O), (8, crouch, SQ_DEEP), (13, leap, loc(0, 0, 0.09)), (17, leap, loc(0, 0, 0.11)),
                      (23, land, SQ_SMALL), (31, REST, O), (38, REST, O)],
        "turn_point_up": [(1, REST, O), (12, turn_half, O), (25, point_up, O), (39, point_up_b, O),
                          (52, point_up, O), (65, turn_half, O), (78, REST, O)],
        "cheer": [(1, REST, O), (6, cheer_dip, SQ_SMALL), (12, cheer_up, loc(0, 0, 0.025)), (18, cheer_l, O),
                  (24, cheer_r, loc(0, 0, 0.02)), (30, cheer_l, O), (36, cheer_r, loc(0, 0, 0.02)),
                  (43, cheer_up, O), (56, REST, O)],
        "spin": spin_keys,
        "no": [(1, REST, O), (8, no_l, O), (15, no_r, O), (22, no_l, O), (29, no_r, O), (38, REST, O)],
    }
    return {"clips": CLIPS}
