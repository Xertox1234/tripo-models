"""Clip template quadruped: calm four-legged mentor (bone-local Euler degrees, bones with roll 0); tail chain tail_01..06, ear_01/02, front_paw, hock, back_paw; IK-planted paws for hop, sit and lie.

Written for Shard2 (rig height in REF_HEIGHT); poses are bone-local Euler turns, so they carry to a
rig with the same bone names and rolls; root offsets and IK targets scale with height (loc()). Ported verbatim from shard2/work/make_clips.py (2026-12-13).
Standard clips: idle, wave, think, point, nod, happy_hop, turn_point_up. Extras: tail_swirl, curl_rest, sit_listen, ear_flick.
"""
from __future__ import annotations

from typing import Any

Turn = tuple[float, float, float]
Pose = dict[str, Turn]
Key = tuple[int, Pose, tuple[float, float, float]]  # frame, turns, root location
IkKey = tuple[int, float, dict[str, tuple[float, float, float]]]

REF_HEIGHT = 0.915
MODE = "euler"
STANDARD = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]


def build(P: Any) -> dict[str, Any]:
    loc = P.loc
    import math
    from mathutils import Euler, Vector

    TAIL = [f"tail_{i:02d}" for i in range(1, 7)]


    def tail(x: float = 0.0, z: float = 0.0, taper: float = 1.0) -> Pose:
        """Spread a total lift x and sweep z along the tail; taper > 1 puts more at the tip."""
        w = [(i + 1) ** (taper - 1) for i in range(6)]
        s = sum(w)
        return {b: (x * wi / s, 0.0, z * wi / s) for b, wi in zip(TAIL, w)}


    def both(name: str, turn: Turn) -> Pose:
        return {f"{name}.L": turn, f"{name}.R": (turn[0], -turn[1], -turn[2])}


    def merge(*poses: Pose) -> Pose:
        out: Pose = {}
        for p in poses:
            out.update(p)
        return out

    Z = (0.0, 0.0, 0.0)
    REST: Pose = {}

    # ---- standard clips ----
    breath_in = merge({"chest": (-1.5, 0, 0), "spine": (-1, 0, 0), "neck": (-1.5, 0, 0), "head": (0, 3, -2)},
                      tail(10, 8), both("ear_01", (-3, 0, 0)))
    breath_out = merge({"chest": (1, 0, 0), "neck": (1, 0, 0), "head": (0, -3, 2)}, tail(4, -8))

    paw_up = merge({"upper_arm.L": (-80, 0, -48), "forearm.L": (35, 0, 0), "front_paw.L": (10, 0, 0),
                    "chest": (-6, 0, 6), "head": (-4, 12, -8), "neck": (-6, 0, 0)}, tail(12, 0))
    paw_wave_a = merge(paw_up, {"forearm.L": (15, 0, -18), "front_paw.L": (-25, 0, 0)})
    paw_wave_b = merge(paw_up, {"forearm.L": (55, 0, 18), "front_paw.L": (40, 0, 0)})

    think = merge({"neck": (-6, 0, 0), "head": (-14, 10, 16), "chest": (-2, 0, 0)},
                  {"ear_01.L": (0, 0, 10), "ear_01.R": (14, 0, 0)}, tail(8, 25, 1.6))
    think_b = merge(think, {"head": (-16, 12, 19)}, tail(10, 32, 1.6))

    point = merge({"root": (0, 0, 22), "upper_arm.L": (-58, 0, -24), "forearm.L": (8, 0, 0),
                   "front_paw.L": (-8, 0, 0), "chest": (-4, 0, 6), "neck": (-4, 0, 0), "head": (-4, 18, -4)},
                  both("ear_01", (-8, 0, 0)), tail(6, -12))
    point_b = merge(point, {"upper_arm.L": (-62, 0, -26), "front_paw.L": (-16, 0, 0)})

    nod_down: Pose = {"neck": (10, 0, 0), "head": (14, 0, 0), "ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0)}
    nod_up: Pose = {"neck": (-2, 0, 0), "head": (-4, 0, 0)}

    crouch = merge({"chest": (3, 0, 0), "neck": (6, 0, 0), "head": (4, 0, 0)},
                   both("upper_arm", (12, 0, 0)), both("forearm", (-14, 0, 0)), both("front_paw", (4, 0, 0)),
                   both("thigh", (-16, 0, 0)), both("shin", (24, 0, 0)), both("hock", (-10, 0, 0)), tail(-6, 0))
    leap = merge({"chest": (-6, 0, 0), "neck": (-10, 0, 0), "head": (-12, 0, 0)},
                 both("upper_arm", (-38, 0, 0)), both("forearm", (55, 0, 0)), both("front_paw", (20, 0, 0)),
                 both("thigh", (24, 0, 0)), both("shin", (-20, 0, 0)), both("hock", (14, 0, 0)),
                 both("ear_01", (-12, 0, 0)), tail(40, 0, 1.4))
    float_pose = merge(leap, both("upper_arm", (-24, 0, 0)), both("forearm", (35, 0, 0)), tail(30, 0, 1.4))

    half_turn = merge({"root": (0, 0, 40), "head": (-6, 12, 0)}, tail(4, -10))
    look_up = merge({"root": (0, 0, 70), "neck": (-28, 0, 0), "head": (-30, 6, 0), "chest": (-6, 0, 0),
                     "upper_arm.L": (-95, 0, -8), "forearm.L": (-10, 0, 0), "front_paw.L": (-20, 0, 0)},
                    both("ear_01", (-10, 0, 0)), tail(18, -16))
    look_up_b = merge(look_up, {"upper_arm.L": (-102, 0, -8), "front_paw.L": (-32, 0, 0)})

    # ---- extras ----
    swirl_l = merge({"head": (0, -14, 0), "chest": (0, 0, -5)}, tail(55, 100, 1.8))
    swirl_r = merge({"head": (0, 14, 0), "chest": (0, 0, 5)}, tail(55, -100, 1.8))
    swirl_up = merge(tail(95, 0, 1.8), {"head": (-8, 0, 0)})

    # Lie down (sphinx) then curl: the legs are placed by IK (see IK below); here only body, head, tail
    # and the paws' own angle. The body bends to her right, head and tail meet at her right side.
    lie = merge({"neck": (18, 0, 0), "head": (6, 0, 0)}, both("front_paw", (-40, 0, 0)),
                both("hock", (-55, 0, 0)), both("back_paw", (20, 0, 0)), tail(-4, -30))
    curl = merge(lie, {"hips": (0, 0, -10), "spine": (0, 0, 12), "chest": (0, 0, 14), "neck": (30, 0, 26),
                       "head": (14, 22, 10)}, tail(-6, -230, 0.8), both("ear_01", (24, 0, 0)))  # shard2: longer body, wider curl

    # Sit: the body pitches 45 deg nose-up about the hips and drops 0.2 m (root, set below), the legs
    # are placed by IK; the neck and head level the gaze, the tail wraps round her right side.
    sit = merge({"chest": (4, 0, 0), "neck": (26, 0, 0), "head": (16, 0, 0)},
                both("hock", (-75, 0, 0)), both("back_paw", (30, 0, 0)), both("front_paw", (-4, 0, 0)),
                tail(50, -95, 1.2))
    listen = merge(sit, {"head": (14, -14, -12)}, {"ear_01.L": (-14, 0, 6), "ear_01.R": (-6, 0, -12)})
    listen_b = merge(sit, {"head": (18, 12, 10)}, {"ear_01.L": (-6, 0, 12), "ear_01.R": (-14, 0, -6)})

    flick = merge({"ear_01.R": (-38, 0, -14), "ear_02.R": (-20, 0, 0), "head": (0, -4, -7)})
    flick_b = merge({"ear_01.R": (8, 0, 4), "head": (0, -2, -3)})

    # Sit root: rotate -45 deg about X around the hip joint H, then drop 0.2 m. Root's axes are world axes.
    _H = Vector(loc(0, 0.10, 0.40))
    _R = Euler((math.radians(-45), 0, 0)).to_matrix()
    _v = _H - _R @ _H + Vector(loc(0, 0, -0.20))
    _SIT_LOC: tuple[float, float, float] = (_v.x, _v.y, _v.z)
    sit["root"] = (-45, 0, 0)
    listen["root"] = listen_b["root"] = (-45, 0, 0)
    SIT_LIFT = _SIT_LOC
    LIE = loc(0.0, 0.0, -0.25)  # shard2: belly is 0.29 m up (the old body 0.23 m), so she drops further
    CLIPS: dict[str, list[Key]] = {
        "idle": [(1, REST, Z), (25, breath_in, loc(0, 0, 0.004)), (49, REST, Z), (73, breath_out, loc(0, 0, -0.002)),
                 (97, REST, Z)],
        "wave": [(1, REST, Z), (12, paw_up, Z), (20, paw_wave_a, Z), (28, paw_wave_b, Z), (36, paw_wave_a, Z),
                 (44, paw_wave_b, Z), (54, paw_up, Z), (66, REST, Z)],
        "think": [(1, REST, Z), (16, think, Z), (40, think_b, Z), (64, think, Z), (80, REST, Z)],
        "point": [(1, REST, Z), (14, point, Z), (30, point_b, Z), (46, point, Z), (62, REST, Z)],
        "nod": [(1, REST, Z), (9, nod_down, Z), (17, nod_up, Z), (25, nod_down, Z), (34, REST, Z)],
        "happy_hop": [(1, REST, Z), (8, crouch, loc(0, 0, -0.022)), (15, leap, loc(0, 0.0, 0.09)),
                      (20, float_pose, loc(0, 0, 0.1)), (26, crouch, loc(0, 0, -0.015)), (34, REST, Z), (40, REST, Z)],
        "turn_point_up": [(1, REST, Z), (14, half_turn, Z), (26, look_up, Z), (40, look_up_b, Z),
                          (52, look_up, Z), (64, half_turn, Z), (76, REST, Z)],
        "tail_swirl": [(1, REST, Z), (14, swirl_l, Z), (28, swirl_up, Z), (42, swirl_r, Z), (56, REST, Z)],
        "curl_rest": [(1, REST, Z), (22, lie, LIE), (40, curl, LIE), (70, curl, LIE),
                      (88, lie, LIE), (108, REST, Z)],
        "sit_listen": [(1, REST, Z), (20, sit, SIT_LIFT), (36, listen, SIT_LIFT),
                       (60, listen_b, SIT_LIFT), (78, sit, SIT_LIFT), (96, REST, Z)],
        "ear_flick": [(1, REST, Z), (5, flick, Z), (9, flick_b, Z), (13, flick, Z), (20, REST, Z)],
    }

    # ---- IK: planted paws for clips where the body moves over the feet ----
    # Targets are world offsets from rest for the wrist (forearm tail) and ankle (shin tail), per side
    # (x is mirrored for .R). Influence 1 = IK places the leg; 0 = the FK keys above.
    PLANT: dict[str, tuple[float, float, float]] = {}
    SIT_T = {"front": loc(0, 0.085, 0.005), "back": loc(0.012, 0.05, -0.085)}
    LIE_T = {"front": loc(0, -0.17, -0.05), "back": loc(0.05, -0.08, -0.095)}  # shard2: longer legs
    IK: dict[str, list[IkKey]] = {
        "happy_hop": [(1, 1, PLANT), (10, 1, PLANT), (13, 0, PLANT), (23, 0, PLANT), (26, 1, PLANT),
                      (40, 1, PLANT)],
        "sit_listen": [(1, 1, PLANT), (20, 1, SIT_T), (78, 1, SIT_T), (96, 1, PLANT)],
        "curl_rest": [(1, 1, PLANT), (22, 1, LIE_T), (88, 1, LIE_T), (108, 1, PLANT)],
    }
    # bone, pole helper, IK helper, pole offset in Y, pole angle. The front pole angle is +90: with -90
    # the IK spun the upper arm ~180 degrees about its own axis (joints in place, shoulder skin twisted;
    # found at export 2026-12-12).
    LEGS = {"front": ("forearm", "pole_front", "ik_front", +0.3, +90),
            "back": ("shin", "pole_back", "ik_back", -0.3, -90)}
    return {"clips": CLIPS, "ik": IK, "legs": LEGS}
