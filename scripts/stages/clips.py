"""Stage 8, clips: key the tutor clips from a body-type template, then check them.

  Blender -b --factory-startup -P scripts/stages/clips.py -- --character NAME [--out DIR] [--src BLEND]
        [--template T] [--check-only]

Reads work/<file>_rig.blend (or --src), writes <file>_clips.blend and <file>_clips_check.json.
Config [clips]:
  template   one of scripts/stages/clip_templates/*.py (biped_long_arm, biped_stocky, biped_chibi, quadruped);
             if left out, the biped template whose proportions (head and arm length over height) are
             nearest is used, and the log always names the nearest one
  extras     the template's extra clips to keep (default: none); the 7 standard clips are always made
  tempo      > 1 slows every clip (frames scale), amplitude scales every turn, bounce scales vertical
             root motion (all default 1)
  extra      optional script run after the template, with P (the Poser), clips, X, Y, Z in scope:
             add or replace entries of `clips` for one-off clips
--template overrides the config (to try another body type); --check-only checks an existing
clips blend (--src) without writing keys.
Checks (warnings, see checks()): clips start and end at rest, idle loops, arms clear the head and
torso, hands are not hidden behind the head from the front, planted feet don't slide.
"""
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

from cliplib import Poser, X, Y, Z, finish, ik_pass, rig_height, write_clips  # noqa: E402
from common import Ctx, log  # noqa: E402

ctx = Ctx([("--src", {"default": None}), ("--template", {"default": None}),
           ("--check-only", {"action": "store_true"})])
cfg = ctx.section("clips")
src = Path(ctx.args.src) if ctx.args.src else ctx.dir / "work" / f"{ctx.file}_rig.blend"
bpy.ops.wm.open_mainfile(filepath=str(src))
rig = ctx.rig
assert rig.pose is not None

STANDARD = ["idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up"]


def load_template(name: str) -> Any:
    path = Path(__file__).resolve().parent / "clip_templates" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"clip_template_{name}", path)
    assert spec is not None and spec.loader is not None, f"no clip template {name}"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------- checks ----------------
def ellipsoid(body: bpy.types.Object, groups: list[str], bone: str) -> tuple[Vector, Vector] | None:
    """Centre and half-axes, in the bone's rest space, of the body vertices mostly weighted to groups."""
    idx = {vg.index for vg in body.vertex_groups if vg.name in groups}
    if not idx:
        return None
    me = cast(bpy.types.Mesh, body.data)
    inv = rig_bone_rest(bone).inverted()
    pts = []
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if g.group in idx)
        if w > 0.5:
            pts.append(inv @ (body.matrix_world @ v.co))
    if len(pts) < 20:
        return None
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return (lo + hi) / 2, (hi - lo) / 2


def rig_bone_rest(bone: str) -> Matrix:
    arm = cast(bpy.types.Armature, rig.data)
    return rig.matrix_world @ arm.bones[bone].matrix_local


def rig_bone_pose(bone: str) -> Matrix:
    assert rig.pose is not None
    return rig.matrix_world @ rig.pose.bones[bone].matrix


def inside(p: Vector, ell: tuple[Vector, Vector], bone: str, shrink: float) -> float:
    """> 1 means p is inside the bone's ellipsoid shrunk by `shrink` (posed)."""
    c, h = ell
    q = rig_bone_pose(bone).inverted() @ p - c
    return 1.0 / max(math.sqrt(sum((q[i] / (h[i] * shrink)) ** 2 for i in range(3))), 1e-6)


REST_DEG = 2.5  # IK-baked quadruped clips start and end ~2 deg off rest (Shard2, approved)
# Approved clips (2026-12-13): bipeds slide at most 2 mm; Shard2's FK legs drift up to 22 mm (a
# swinging leg near the floor reads as planted, and the front legs ride on the chest).
SLIDE_BIPED, SLIDE_QUAD = 0.010, 0.025
moves_feet: list[str] = []  # clips that move the feet on purpose (from the template)


def turn_deg(q: Quaternion) -> float:
    d = math.degrees(q.angle)
    return min(d, 360 - d)  # a full spin ends where it started


def unturned(p: Vector) -> Vector:
    """World position with the root bone's turn about Z undone (about the root)."""
    assert rig.pose is not None
    yaw = rig.pose.bones["root"].matrix.to_euler().z
    return Matrix.Rotation(-yaw, 3, "Z") @ (p - rig.pose.bones["root"].matrix.translation) \
        + rig.pose.bones["root"].matrix.translation


def checks() -> dict[str, Any]:
    scene = bpy.context.scene
    assert scene is not None and rig.pose is not None
    anim = rig.animation_data_create()
    names = {b.name for b in rig.pose.bones}
    body = bpy.data.objects.get(f"{ctx.prefix}Body")
    head_ell = ellipsoid(body, ["head"], "head") if body and "head" in names else None
    torso_ell = ellipsoid(body, ["chest", "spine"], "chest") if body and "chest" in names else None
    arm_bones = [f"{b}.{s}" for b in ("upper_arm", "forearm", "hand") for s in "LR" if f"{b}.{s}" in names]
    biped = "hand.L" in names
    feet = [b for b in names if b.split(".")[0] in ("foot", "front_paw", "back_paw")]
    ax_x = ax_z = 0
    if head_ell:
        rot = rig_bone_rest("head").to_3x3()
        cols = [rot.col[i].normalized() for i in range(3)]
        ax_x = max(range(3), key=lambda i: abs(cols[i].dot(X)))
        ax_z = max(range(3), key=lambda i: abs(cols[i].dot(Z)))
    report: dict[str, Any] = {}
    for action in bpy.data.actions:
        name = action.name
        anim.action = action
        f0, f1 = (int(v) for v in action.frame_range)
        res: dict[str, Any] = {}

        def pose_at(f: int) -> tuple[dict[str, Quaternion], Vector]:
            scene.frame_set(f)
            return ({pb.name: pb.rotation_quaternion.copy() for pb in rig.pose.bones},
                    rig.pose.bones["root"].location.copy())

        a, la = pose_at(f0)
        b, lb = pose_at(f1)
        if name == "idle":
            res["loop_deg"] = round(max(math.degrees(a[n].rotation_difference(b[n]).angle) for n in a), 2)
            res["loop_mm"] = round((la - lb).length * 1000, 2)
        else:
            res["start_deg"] = round(max(turn_deg(q) for q in a.values()), 2)
            res["end_deg"] = round(max(turn_deg(q) for q in b.values()), 2)
            res["end_mm"] = round(max(la.length, lb.length) * 1000, 2)
        scene.frame_set(f0)
        rest_feet = {ft: unturned(rig_bone_pose(ft).translation) for ft in feet}
        head_hits, torso_hits, hidden, slide = [], [], [], 0.0
        for f in range(f0, f1 + 1, 2):
            scene.frame_set(f)
            if head_ell and biped:
                hm = rig_bone_pose("head")
                hc = hm @ head_ell[0]
                for ab in arm_bones:
                    pb = rig.pose.bones[ab]
                    for k in range(5):
                        p = rig.matrix_world @ pb.head.lerp(pb.tail, k / 4)
                        if inside(p, head_ell, "head", 0.9) > 1.0 and f not in head_hits:
                            head_hits.append(f)
                        if torso_ell and ab.startswith(("forearm", "hand")) and \
                                inside(p, torso_ell, "chest", 0.75) > 1.0 and f not in torso_hits:
                            torso_hits.append(f)
                for s in "LR":
                    hand = rig.matrix_world @ rig.pose.bones[f"hand.{s}"].tail
                    # front view looks along +Y: the hand hides if behind the head centre and inside
                    # the head's outline as seen from the front (the head axes nearest world X and Z)
                    q = hm.inverted() @ hand - head_ell[0]
                    hh = head_ell[1]
                    in_outline = (q[ax_x] / hh[ax_x]) ** 2 + (q[ax_z] / hh[ax_z]) ** 2 < 1.0
                    if in_outline and hand.y > hc.y and f not in hidden:
                        hidden.append(f)
            # planted feet, in world space with the root's turn taken out (a turn on the spot is
            # not a slide): a foot within 5 mm of its rest height must not drift sideways
            for ft in feet:
                p = unturned(rig_bone_pose(ft).translation)
                r = rest_feet[ft]
                if abs(p.z - r.z) < 0.005:
                    slide = max(slide, math.hypot(p.x - r.x, p.y - r.y))
        res["arm_in_head_frames"] = len(head_hits)
        res["arm_in_torso_frames"] = len(torso_hits)
        res["hand_hidden_frames"] = len(hidden)
        res["foot_slide_mm"] = round(slide * 1000, 1)
        warn = []
        if name == "idle" and (res["loop_deg"] > REST_DEG or res["loop_mm"] > 1):
            warn.append("idle does not loop")
        if name != "idle" and (res["start_deg"] > REST_DEG or res["end_deg"] > REST_DEG or res["end_mm"] > 1):
            warn.append("does not start and end at rest")
        if head_hits:
            warn.append(f"arm inside the head on {len(head_hits)} sampled frames (first {head_hits[0]})")
        if torso_hits:
            warn.append(f"forearm or hand inside the torso on {len(torso_hits)} sampled frames (first {torso_hits[0]})")
        if hidden:
            warn.append(f"a hand is hidden behind the head from the front on {len(hidden)} sampled frames")
        if slide > (SLIDE_BIPED if biped else SLIDE_QUAD) and name not in moves_feet:
            warn.append(f"a planted foot slides {slide * 1000:.0f} mm")
        res["warnings"] = warn
        report[name] = res
        log("check", f"{name}: {'; '.join(warn) if warn else 'ok'}")
    return report


# ---------------- build ----------------
def suggest() -> str | None:
    """The biped template whose reference character's proportions are nearest this rig's."""
    arm = cast(bpy.types.Armature, rig.data)
    bones = arm.bones
    if "hand.L" not in bones:
        return "quadruped" if "front_paw.L" in bones else None
    h = rig_height(rig)
    head = (bones["head"].tail_local.z - bones["head"].head_local.z) / h
    reach = sum(bones[f"{b}.L"].length for b in ("upper_arm", "forearm", "hand")) / h
    best, dist = None, 9.0
    for path in sorted((Path(__file__).resolve().parent / "clip_templates").glob("biped_*.py")):
        props = load_template(path.stem).PROPORTIONS
        d = math.hypot(head - props["head"], reach - props["arm"])
        if d < dist:
            best, dist = path.stem, d
    log("clips", f"proportions: head {head:.3f}, arm {reach:.3f} of height -> nearest template {best}")
    return best


tname = ctx.args.template or cfg.get("template") or suggest()
assert tname, "no [clips] template in the config and no template fits this rig"
if not ctx.args.template and cfg.get("template"):
    suggest()
T = load_template(tname)
P = Poser(rig, T.REF_HEIGHT or rig_height(rig))
built = T.build(P)
moves_feet = list(built.get("moves_feet", []))
if not ctx.args.check_only:
    keep = list(STANDARD) + [e for e in cfg.get("extras", []) if e in built["clips"]]
    missing = [e for e in cfg.get("extras", []) if e not in built["clips"]]
    if missing and not ctx.args.template:
        sys.exit(f"[clips] extras not in template {tname}: {missing}")
    clips = {k: v for k, v in built["clips"].items() if k in keep}
    if cfg.get("extra") and not ctx.args.template:
        exec(compile(ctx.path(cfg["extra"]).read_text(), str(ctx.path(cfg["extra"])), "exec"),
             {"P": P, "clips": clips, "X": X, "Y": Y, "Z": Z, "ctx": ctx})
    log("clips", f"template {tname} (height {P.height:.3f} m, scale {P.s:.3f}), clips {list(clips)}")
    write_clips(rig, clips, T.MODE, float(cfg.get("tempo", 1.0)), float(cfg.get("amplitude", 1.0)),
                float(cfg.get("bounce", 1.0)))
    ik = {k: v for k, v in built.get("ik", {}).items() if k in clips}
    if ik:
        ik_pass(rig, ik, built["legs"])
    end = finish(rig)
    out = ctx.out("clips.blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
    log("clips", "saved", out, f"(idle 1-{end})")

report = checks()
rpt = ctx.out("clips_check.json")
rpt.write_text(json.dumps(report, indent=1))
n = sum(1 for r in report.values() if r["warnings"])
log("check", f"{n} of {len(report)} clips with warnings -> {rpt}")
