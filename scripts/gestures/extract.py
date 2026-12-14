"""Read a clip out of a rig as a library gesture: the opposite of build.write_action.

The result is a *sampled* gesture: turns per role at the frames needed to reproduce the motion within
a tolerance when the keys are joined by straight-line interpolation (which is how build keys a sampled
gesture). The profile's scale and limits are not undone, so a profile that sets either is refused:
applied again through that profile, the stored gesture would not be the clip it was read from.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Quaternion, Vector

from . import rigmath
from .build import RigContext
from .schema import SchemaError, Gesture, Key, Pose, RoleTurn, Turn

ROOT_TOLERANCE = 0.0005  # of the rig's height


def _angle(a: Quaternion, b: Quaternion) -> float:
    return math.degrees(2 * math.acos(min(1.0, abs(a.dot(b)))))


def sample_turns(rig: bpy.types.Object, action: bpy.types.Action, roles: rigmath.RoleMap,
                 frames: list[float]) -> tuple[list[dict[str, Quaternion]], list[Vector]]:
    """What the action does to each mapped bone at each frame (frames may be fractional).

    Per bone: its turn from rest in armature axes, relative to its nearest mapped ancestor (so the
    motion of bones the map leaves out is carried by their children). Read from the evaluated pose,
    so constraints and any rotation mode on the source are taken as seen. Also the root bone's
    movement from rest, in the armature's units along the character's (world) axes.
    """
    scene = bpy.context.scene
    arm = rig.data
    assert scene is not None and rig.pose is not None and isinstance(arm, bpy.types.Armature)
    bones = [b for names in roles.bones.values() for b in names]
    mapped = set(bones)
    ancestor: dict[str, str | None] = {}
    for b in bones:
        p = arm.bones[b].parent
        while p is not None and p.name not in mapped:
            p = p.parent
        ancestor[b] = p.name if p is not None else None
    rest_inv = {b: rigmath.rest(arm.bones[b]).inverted() for b in bones}
    root = roles.bones["root"][0]
    root_rest = arm.bones[root].head_local.copy()
    w = rigmath.world_turn(rig)
    anim = rig.animation_data_create()
    before, frame_before = anim.action, scene.frame_current
    anim.action = action
    if anim.action_slot is None:  # Blender found nothing in the action for this object
        anim.action = before
        raise SchemaError(f"action {action.name!r} does not animate {rig.name!r} (it was made for another object)")
    turns: list[dict[str, Quaternion]] = []
    moves: list[Vector] = []
    last: dict[str, Quaternion] = {}
    for f in frames:
        whole = int(math.floor(f))
        scene.frame_set(whole, subframe=f - whole)
        turned = {b: rig.pose.bones[b].matrix.to_3x3().normalized() @ rest_inv[b] for b in bones}
        row: dict[str, Quaternion] = {}
        for b in bones:
            up = ancestor[b]
            q = (turned[up].inverted() @ turned[b] if up is not None else turned[b]).to_quaternion()
            if b in last and q.dot(last[b]) < 0:
                q.negate()
            row[b] = last[b] = q
        turns.append(row)
        moves.append(w @ (rig.pose.bones[root].matrix.translation - root_rest))
    anim.action = before
    scene.frame_set(frame_before)
    return turns, moves


def reduce_keys(rots: list[dict[str, Quaternion]], locs: list[Vector], tolerance_deg: float,
                tolerance_loc: float) -> list[int]:
    """Indices to keep so straight-line interpolation between them stays within the tolerances."""
    keep = {0, len(rots) - 1}
    stack = [(0, len(rots) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        worst, at = 0.0, -1
        for i in range(a + 1, b):
            t = (i - a) / (b - a)
            err = (locs[i] - locs[a].lerp(locs[b], t)).length / tolerance_loc if tolerance_loc > 0 else 0.0
            for bone, q in rots[i].items():
                qa, qb = rots[a][bone], rots[b][bone]
                mid = Quaternion([qa[k] + (qb[k] - qa[k]) * t for k in range(4)]).normalized()
                err = max(err, _angle(q, mid) / tolerance_deg)
            if err > worst:
                worst, at = err, i
        if worst > 1.0:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return sorted(keep)


def _round(t: Turn) -> Turn:
    return (round(t[0], 4), round(t[1], 4), round(t[2], 4))


def gesture_from_samples(name: str, ctx: RigContext, turns: list[dict[str, Quaternion]], moves: list[Vector],
                         tolerance_deg: float, loop: bool) -> Gesture:
    """Make a sampled gesture from sample_turns output (one sample per output frame, starting at frame 1)."""
    keep = reduce_keys(turns, moves, tolerance_deg, ROOT_TOLERANCE * ctx.height)
    kept: dict[str, list[Turn]] = {}  # bone -> one turn per kept frame, relative to the reference pose
    for bone in turns[0]:
        near: Turn | None = None
        series: list[Turn] = []
        for i in keep:
            before, after = ctx.frames[bone]
            m = before.inverted() @ turns[i][bone].to_matrix() @ after.inverted()
            near = rigmath.matrix_turn(m, near)
            series.append(_round(near))
        kept[bone] = series
    still = {bone for bone, series in kept.items() if all(max(abs(c) for c in t) < 0.01 for t in series)}
    g = Gesture(name, ctx.body.name, "sampled", loop, 24)
    for n, i in enumerate(keep):
        pose: Pose = {}
        for role, names in ctx.roles.bones.items():
            if all(b in still for b in names):
                continue
            pose[role] = RoleTurn(kept[names[0]][n]) if len(names) == 1 else RoleTurn(per_bone=[kept[b][n] for b in names])
        offset = moves[i] / ctx.height
        g.keys.append(Key(i + 1, None, (round(offset.x, 5), round(offset.y, 5), round(offset.z, 5)), pose))
    return g


def extract_action(rig: bpy.types.Object, action: bpy.types.Action, name: str, ctx: RigContext,
                   tolerance_deg: float = 0.25, loop: bool = False) -> Gesture:
    tuned = [k for k, v in ctx.profile.scale.items() if v != 1.0]
    if tuned or ctx.profile.limits:
        what = " and ".join(w for w, on in (("scale", tuned), ("limits", ctx.profile.limits)) if on)
        raise SchemaError(f"the profile sets {what}, which extract cannot undo: the stored gesture would play differently "
                          f"through this profile than the clip does. Extract with a copy of the profile without {what}")
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    turns, moves = sample_turns(rig, action, ctx.roles, [float(f) for f in range(f0, f1 + 1)])
    return gesture_from_samples(name, ctx, turns, moves, tolerance_deg, loop)
