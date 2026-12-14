"""Clip template biped_long_arm: heavy, slow gentle giant; long arms with fists near the knees, head low between high shoulders, small bounces.

Written for Joe (rig height in REF_HEIGHT); poses are world-axis turns and arm directions, so they
carry to another rig with the same bone names; root offsets scale with height (loc()), arm rest
directions and leg lengths come from the rig. Ported verbatim from joe/work/make_clips.py (2026-12-13).
Standard clips: idle, wave, think, point, nod, happy_hop, turn_point_up. Extras: chest_tap, knuckle_lean, shrug.
"""
from __future__ import annotations

from typing import Any

from cliplib import Key, Loc, Pose  # noqa: F401  (annotations)

REF_HEIGHT = 1.70
# head bone length and arm length (upper arm + forearm + hand) as fractions of rig height
PROPORTIONS = {"head": 0.235, "arm": 0.513}
MODE = "world"
STANDARD = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]


def build(P: Any) -> dict[str, Any]:
    t, arm, arms, squat, merge, loc = P.t, P.arm, P.arms, P.squat, P.merge, P.loc
    X, Y, Z = P.X, P.Y, P.Z

    def add(lc, dz):
        return (lc[0], lc[1], lc[2] + dz)

    O: Loc = (0.0, 0.0, 0.0)
    REST: Pose = {}
    # Relaxed gorilla arms: a little closer in than Meshy's A-pose, fists forward.
    HANG = ((0.50, -0.12, -0.86), (0.52, -0.40, -0.75), (0.55, -0.55, -0.62))

    # ---- standard clips ----
    # idle: slow heavy breathing with a glance to each side (head movement matters for Joe).
    breath_in = merge({"chest": t((X, -2.5)), "spine": t((X, -1.0)), "head": t((X, 1.5)),
                       "shoulder.L": t((Y, -3)), "shoulder.R": t((Y, 3))},
                      arms((0.54, -0.10, -0.84), (0.56, -0.38, -0.73)))
    glance_l = merge({"head": t((Z, 16), (Y, 3)), "neck": t((Z, 5)), "chest": t((Z, 2))}, arms(*HANG))
    glance_r = merge({"head": t((Z, -14), (Y, -3)), "neck": t((Z, -4)), "chest": t((Z, -2))}, arms(*HANG))
    breath_out = merge({"chest": t((X, 1.0)), "head": t((X, -1.0))}, arms(*HANG))

    wave_base = merge({"chest": t((Y, -3)), "head": t((Y, -6), (Z, 5)), "shoulder.L": t((Y, -10))},
                      arm("R", *HANG))
    wave_up = merge(wave_base, arm("L", (0.80, -0.15, 0.55), (0.35, -0.20, 0.92), (0.30, -0.20, 0.93)))
    wave_a = merge(wave_base, arm("L", (0.80, -0.15, 0.55), (0.00, -0.20, 0.98), (-0.20, -0.20, 0.96)))
    wave_b = merge(wave_base, arm("L", (0.80, -0.15, 0.55), (0.62, -0.20, 0.76), (0.78, -0.20, 0.59)))

    # think: right fist up under the chin, head tilted and turned away a little.
    think = merge({"head": t((Y, 10), (X, -6), (Z, -10)), "neck": t((Z, -4)), "chest": t((X, 3)),
                   "shoulder.R": t((Y, 5))},
                  arm("R", (-0.12, -0.78, -0.62), (-0.45, -0.25, 0.86), (-0.30, -0.65, 0.70)),
                  arm("L", (0.45, -0.35, -0.82), (0.10, -0.80, -0.59)))
    think_b = merge(think, {"head": t((Y, 12), (X, -8), (Z, -14)), "neck": t((Z, -5))})

    point = merge({"chest": t((Z, 8)), "spine": t((Z, 4)), "head": t((Z, 24), (X, 2)), "shoulder.L": t((Y, -6))},
                  arm("L", (1.0, -0.30, 0.02), (1.0, -0.32, 0.06), (1.0, -0.30, 0.08)), arm("R", *HANG))
    point_b = merge(point, arm("L", (1.0, -0.30, 0.08), (1.0, -0.32, 0.10), (1.0, -0.30, 0.02)))

    nod_down: Pose = {"head": t((X, 16)), "neck": t((X, 6)), "chest": t((X, 2))}
    nod_up: Pose = {"head": t((X, -6)), "neck": t((X, -2))}

    # happy_hop: a grounded, pleased bounce; small for a heavy body, fists swing up.
    sq_small, SQ_SMALL = squat(16)
    sq_deep, SQ_DEEP = squat(28)
    crouch = merge(sq_deep, {"spine": t((X, 8)), "chest": t((X, 6)), "head": t((X, -8))},
                   arms((0.40, -0.35, -0.85), (0.30, -0.55, -0.78)))
    leap = merge({"spine": t((X, -3)), "chest": t((X, -5)), "head": t((X, -8)),
                  "foot.L": t((X, 18)), "foot.R": t((X, 18))},
                 arms((0.70, -0.30, 0.20), (0.55, -0.50, 0.65)))
    land = merge(sq_small, {"spine": t((X, 4)), "head": t((X, 4))}, arms((0.55, -0.25, -0.80), (0.55, -0.50, -0.67)))

    turn_half = merge({"root": t((Z, 18)), "head": t((Z, 10))})
    point_up = merge({"root": t((Z, 34)), "chest": t((X, -5)), "neck": t((X, -6)), "head": t((X, -18), (Z, 12)),
                      "shoulder.L": t((Y, -12))},
                     arm("L", (0.60, -0.25, 0.76), (0.34, -0.30, 0.89), (0.26, -0.36, 0.90)), arm("R", *HANG))
    point_up_b = merge(point_up, arm("L", (0.60, -0.25, 0.76), (0.30, -0.36, 0.88), (0.20, -0.46, 0.86)))

    # ---- extras ----
    # chest_tap: a proud, gentle double tap on the hexagon core with the right fist.
    tap_ready = merge({"head": t((X, 6), (Z, -4)), "chest": t((X, -3))},
                      arm("R", (0.25, -0.75, -0.62), (-0.92, -0.35, 0.18), (-0.95, -0.25, 0.10)), arm("L", *HANG))
    tap_hit = merge({"head": t((X, 9), (Z, -4)), "chest": t((X, -1))},
                    arm("R", (0.22, -0.72, -0.66), (-0.95, -0.15, 0.27), (-0.96, 0.05, 0.25)), arm("L", *HANG))
    tap_proud = merge({"head": t((X, -8), (Y, 4)), "chest": t((X, -5)), "spine": t((X, -2))},
                      arm("R", (0.25, -0.75, -0.62), (-0.85, -0.45, 0.30), (-0.90, -0.40, 0.20)), arm("L", *HANG))

    # knuckle_lean: bends forward onto straight arms, fists toward the floor, looking up, listening.
    sq_lean, SQ_LEAN = squat(26)
    lean = merge(sq_lean, {"spine": t((X, 18)), "chest": t((X, 14)), "neck": t((X, -10)), "head": t((X, -18))},
                 arms((0.22, -0.30, -0.93), (0.18, -0.25, -0.95), (0.15, -0.20, -0.97)))
    lean_listen_a = merge(lean, {"head": t((X, -18), (Y, 16), (Z, -10))})
    lean_listen_b = merge(lean, {"head": t((X, -20), (Y, 20), (Z, -14)), "chest": t((X, 14), (Z, -4))})

    # shrug: shoulders up, fists open out to the sides, head tilts.
    shrug = merge({"shoulder.L": t((Y, -14)), "shoulder.R": t((Y, 14)), "neck": t((X, 4)),
                   "head": t((Y, 10), (X, -3)), "chest": t((X, -2))},
                  arms((0.45, -0.25, -0.86), (0.75, -0.60, 0.05), (0.85, -0.50, 0.10)))
    shrug_b = merge(shrug, {"head": t((Y, 13), (X, -4), (Z, 4))})

    CLIPS: dict[str, list[Key]] = {
        "idle": [(1, REST, O), (30, breath_in, loc(0, 0, 0.005)), (60, glance_l, O), (75, glance_l, O),
                 (100, breath_in, loc(0, 0, 0.004)), (130, glance_r, O), (145, glance_r, O),
                 (170, breath_out, loc(0, 0, -0.002)), (193, REST, O)],
        "wave": [(1, REST, O), (16, wave_up, O), (26, wave_a, O), (36, wave_b, O), (46, wave_a, O),
                 (56, wave_b, O), (68, wave_up, O), (84, REST, O)],
        "think": [(1, REST, O), (20, think, O), (48, think_b, O), (74, think, O), (94, REST, O)],
        "point": [(1, REST, O), (18, point, O), (36, point_b, O), (54, point, O), (74, REST, O)],
        "nod": [(1, REST, O), (12, nod_down, O), (22, nod_up, O), (32, nod_down, O), (44, REST, O)],
        "happy_hop": [(1, REST, O), (10, crouch, SQ_DEEP), (17, leap, loc(0, 0, 0.05)), (21, leap, loc(0, 0, 0.06)),
                      (27, land, SQ_SMALL), (37, REST, O), (46, REST, O)],
        "turn_point_up": [(1, REST, O), (16, turn_half, O), (30, point_up, O), (44, point_up_b, O),
                          (58, point_up, O), (74, turn_half, O), (90, REST, O)],
        "chest_tap": [(1, REST, O), (14, tap_ready, O), (20, tap_hit, O), (25, tap_ready, O), (30, tap_hit, O),
                      (36, tap_ready, O), (50, tap_proud, O), (64, tap_proud, O), (80, REST, O)],
        "knuckle_lean": [(1, REST, O), (22, lean, SQ_LEAN), (44, lean_listen_a, SQ_LEAN),
                         (70, lean_listen_b, SQ_LEAN), (90, lean, SQ_LEAN), (112, REST, O)],
        "shrug": [(1, REST, O), (14, shrug, loc(0, 0, 0.01)), (30, shrug_b, loc(0, 0, 0.01)), (46, REST, O)],
    }
    return {"clips": CLIPS}
