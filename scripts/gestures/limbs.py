"""Limb targets: keep a foot or paw planted, or move it to a target, while the body moves over it.

For each limb the gesture places, a temporary two-bone IK is set up (a target bone at the end of the
lower bone, a pole bone on the side the joint already bends), its weight and target are keyed from the
gesture, the result is baked onto the limb's own bones, and every helper is removed again. The rig
ends with the bones it started with and no constraints. (Made general from Shard's make_clips.py.)
"""
from __future__ import annotations

import math
from typing import Literal, cast

import bpy
from mathutils import Matrix, Quaternion, Vector

from .build import RigContext, action_fcurves
from .rigmath import limb_length, world_turn
from .schema import Gesture, SchemaError

HELPER = "gesture_ik"  # prefix of every temporary bone
POLE_DISTANCE = 0.9    # of the limb's length, from the joint
POLE_ANGLES = (-90.0, 90.0, 0.0, 180.0)
PREBEND = 0.5          # degrees given to a dead straight limb's joint before the IK runs


def _limb_bones(ctx: RigContext, limb: str, side: str) -> tuple[str, str]:
    spec = ctx.body.limbs[limb]
    return ctx.roles.bones[f"{spec.upper}.{side}"][0], ctx.roles.bones[f"{spec.lower}.{side}"][0]


def _bend(arm: bpy.types.Armature, upper: str, lower: str, fallback: Vector) -> tuple[Vector, bool]:
    """The direction the joint sticks out from the hip-to-ankle line in the rest pose, and whether the limb
    is dead straight; then the direction is the body type's (`fallback`, in the armature's axes)."""
    root, joint, end = arm.bones[upper].head_local, arm.bones[lower].head_local, arm.bones[lower].tail_local
    line = (end - root).normalized()
    bend = (joint - root) - line * (joint - root).dot(line)
    straight = bend.length < 1e-4 * (end - root).length
    if straight:
        bend = fallback - line * fallback.dot(line)
    return bend.normalized(), straight


def _prebend(action: bpy.types.Action, arm: bpy.types.Armature, lower: str, bend: Vector) -> None:
    """Turn the lower bone a fraction of a degree at every key, so the joint is a little out toward `bend`.
    IK cannot fold a dead straight limb along its own line: it needs to be told which way the joint goes."""
    bone = arm.bones[lower]
    along = (bone.tail_local - bone.head_local).normalized()
    axis = cast(Vector, along.cross(-bend)).normalized()
    turn = Matrix.Rotation(math.radians(PREBEND), 3, (axis.x, axis.y, axis.z))
    r = bone.matrix_local.to_3x3()
    nudge = (r.inverted() @ turn @ r).to_quaternion()
    path = f'pose.bones["{lower}"].rotation_quaternion'
    curves = sorted((fc for fc in action_fcurves(action) if fc.data_path == path), key=lambda fc: fc.array_index)
    if len(curves) != 4:
        return
    for i in range(len(curves[0].keyframe_points)):
        q = Quaternion([fc.keyframe_points[i].co[1] for fc in curves]) @ nudge
        for fc, value in zip(curves, (q.w, q.x, q.y, q.z)):
            kp = fc.keyframe_points[i]
            kp.handle_left[1] += value - kp.co[1]
            kp.handle_right[1] += value - kp.co[1]
            kp.co[1] = value
    for fc in curves:
        fc.update()


def _pole_angle(arm: bpy.types.Armature, upper: str, lower: str, pole_at: Vector) -> float:
    """The pole angle (degrees) at which the IK leaves the rest pose as it is, for this pole position."""
    base, end = arm.bones[upper], arm.bones[lower]
    along = base.tail_local - base.head_local
    normal = cast(Vector, (end.tail_local - base.head_local).cross(pole_at - base.head_local))
    axis = cast(Vector, normal.cross(along))
    x = base.matrix_local.to_3x3().col[0]
    if axis.length < 1e-8:
        return 0.0
    angle = x.angle(axis)
    turn = cast(Vector, x.cross(axis))
    if turn.length > 1e-8 and turn.angle(along) < 1.0:
        angle = -angle
    return math.degrees(angle)


def _mode(rig: bpy.types.Object, mode: Literal["OBJECT", "EDIT", "POSE"]) -> None:
    assert bpy.context.view_layer is not None
    bpy.context.view_layer.objects.active = rig
    if rig.mode != mode:
        bpy.ops.object.mode_set(mode=mode)


def _rest_change(rig: bpy.types.Object, bones: tuple[str, str]) -> float:
    assert bpy.context.view_layer is not None and rig.pose is not None
    bpy.context.view_layer.update()
    arm = cast(bpy.types.Armature, rig.data)
    return sum((rig.pose.bones[b].matrix.to_3x3().normalized() @ arm.bones[b].matrix_local.to_3x3().inverted())
               .to_quaternion().angle for b in bones)


def place_limbs(rig: bpy.types.Object, action: bpy.types.Action, gesture: Gesture, ctx: RigContext) -> None:
    """Apply the gesture's limb keys to `action` (already keyed and active on the rig) and bake them in."""
    scene = bpy.context.scene
    arm = cast(bpy.types.Armature, rig.data)
    assert scene is not None and rig.pose is not None and rig.animation_data is not None
    w_inv = world_turn(rig).inverted()  # offsets are in the character's axes; the helpers live in the armature's
    limbs = [(limb, side) for limb in gesture.limbs for side in ("L", "R")]
    lengths = {(limb, side): limb_length(rig, ctx.roles, ctx.body.limbs[limb], side) for limb, side in limbs}
    bends = {(limb, side): _bend(arm, *_limb_bones(ctx, limb, side), w_inv @ Vector(ctx.body.limbs[limb].bend))
             for limb, side in limbs}
    for (limb, side), (bend, straight) in bends.items():
        if straight:
            _prebend(action, arm, _limb_bones(ctx, limb, side)[1], bend)
    scene.frame_set(int(action.frame_range[0]))

    # helper bones: a target at the end of the lower bone, and a pole
    _mode(rig, "EDIT")
    helpers: list[str] = []
    for limb, side in limbs:
        upper, lower = _limb_bones(ctx, limb, side)
        length = lengths[limb, side]
        spec = ctx.profile.pole.get(limb)
        if spec is not None and spec.offset is not None:
            o = spec.offset
            pole_at = arm.bones[lower].head_local + w_inv @ Vector((o[0] if side == "L" else -o[0], o[1], o[2])) * length
        else:
            pole_at = arm.bones[lower].head_local + bends[limb, side][0] * POLE_DISTANCE * length
        for name, at in ((f"{HELPER}_target_{limb}.{side}", arm.bones[lower].tail_local.copy()),
                         (f"{HELPER}_pole_{limb}.{side}", pole_at)):
            eb = arm.edit_bones.new(name)
            eb.head, eb.tail = at, at + Vector((0.0, 0.05, 0.0))  # along +Y with no roll: its axes are the armature's
            eb.roll = 0.0
            eb.use_deform = False
            helpers.append(name)
    _mode(rig, "POSE")

    # constraints; the pole angle is the profile's, else the one that leaves the rest pose alone
    for limb, side in limbs:
        upper, lower = _limb_bones(ctx, limb, side)
        con = cast(bpy.types.KinematicConstraint, rig.pose.bones[lower].constraints.new("IK"))
        con.name = HELPER
        con.target, con.subtarget = rig, f"{HELPER}_target_{limb}.{side}"
        con.pole_target, con.pole_subtarget = rig, f"{HELPER}_pole_{limb}.{side}"
        con.chain_count = 2
        spec = ctx.profile.pole.get(limb)
        if spec is not None and spec.angle is not None:
            con.pole_angle = math.radians(spec.angle)
        else:
            rig.animation_data.action = None  # judge against the rest pose, not the keyed one
            for pb in rig.pose.bones:
                pb.matrix_basis.identity()
            best = (float("inf"), 0.0)
            pole_at = rig.pose.bones[f"{HELPER}_pole_{limb}.{side}"].bone.head_local
            for angle in (_pole_angle(arm, upper, lower, pole_at), *POLE_ANGLES):
                con.pole_angle = math.radians(angle)
                con.influence = 1.0
                best = min(best, (_rest_change(rig, (upper, lower)), angle))
            con.pole_angle = math.radians(best[1])
            rig.animation_data.action = action
        con.influence = 0.0

    # keys: how strongly each limb is placed, and where its end goes
    for limb, keys in gesture.limbs.items():
        for side in ("L", "R"):
            _upper, lower = _limb_bones(ctx, limb, side)
            con = rig.pose.bones[lower].constraints[HELPER]
            target = rig.pose.bones[f"{HELPER}_target_{limb}.{side}"]
            for key in keys:
                con.influence = key.weight
                con.keyframe_insert("influence", frame=key.frame)
                o = key.offset
                target.location = w_inv @ Vector((o[0] if side == "L" else -o[0], o[1], o[2])) * lengths[limb, side]
                target.keyframe_insert("location", frame=key.frame)

    # bake onto the real bones, then remove every helper and every curve that drove one
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.nla.bake(frame_start=f0, frame_end=f1, only_selected=True, visual_keying=True,
                     clear_constraints=False, use_current_action=True, bake_types={"POSE"})
    for limb, side in limbs:
        pb = rig.pose.bones[_limb_bones(ctx, limb, side)[1]]
        pb.constraints.remove(pb.constraints[HELPER])
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:  # pyright: ignore[reportAttributeAccessIssue]
                for fc in [fc for fc in bag.fcurves if "constraints[" in fc.data_path or HELPER in fc.data_path]:
                    bag.fcurves.remove(fc)
    _mode(rig, "EDIT")
    for h in helpers:
        arm.edit_bones.remove(arm.edit_bones[h])
    _mode(rig, "OBJECT")
    assert not [fc for fc in action_fcurves(action) if HELPER in fc.data_path]


def twist_guard(rig: bpy.types.Object, action: bpy.types.Action, ctx: RigContext, limit_deg: float = 30.0) -> float:
    """The worst spin of a limb bone about its own length in the clip. Raises above the limit: IK with a
    wrong pole angle puts the joints in the right place with the bone spun round, which twists the skin."""
    scene = bpy.context.scene
    assert scene is not None and rig.pose is not None
    anim = rig.animation_data_create()
    before, frame_before = anim.action, scene.frame_current
    anim.action = action
    bones = [b for limb in ctx.body.limbs for side in ("L", "R") for b in _limb_bones(ctx, limb, side)]
    worst, where = 0.0, ("", 0)
    for f in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
        scene.frame_set(f)
        for b in bones:
            q = rig.pose.bones[b].matrix_basis.to_quaternion()
            twist = abs(math.degrees(2 * math.atan2(q.y, q.w)))
            twist = min(twist, 360 - twist)
            if twist > worst:
                worst, where = twist, (b, f)
    anim.action = before
    scene.frame_set(frame_before)
    if worst > limit_deg:
        raise SchemaError(f"clip {action.name!r}: {where[0]} is spun {worst:.0f} degrees about its own length at frame "
                          f"{where[1]} (limit {limit_deg:.0f}): check the pole angle for that limb in the profile")
    return worst
