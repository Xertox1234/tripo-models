"""Write gestures onto a rig as actions, to the tutor's clip contract.

Contract: one action per clip, named exactly as the clip; each on its own muted NLA track of the same
name with one strip of the same name from frame 1 (the glTF exporter writes every such action);
`idle` left as the active action; pose back at rest; 24 fps; no bone added or removed.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

from . import rigmath
from .schema import (Body, Gesture, Key, Pose, Profile, RoleTurn, SchemaError, Turn, base_role, load_body,
                     load_gesture)

MAX_BONES = 60
FPS = 24


@dataclass
class RigContext:
    rig: bpy.types.Object
    body: Body
    profile: Profile
    roles: rigmath.RoleMap
    corrections: dict[str, Matrix]
    height: float
    frames: dict[str, tuple[Matrix, Matrix]] = field(default_factory=dict)  # rigmath.bone_frames

    def __post_init__(self) -> None:
        if not self.frames:
            self.frames = rigmath.bone_frames(self.rig, self.roles, self.corrections)


@dataclass
class ApplyResult:
    clips: list[str]
    skipped_roles: list[str]
    bone_count: int


def check_lean(rig: bpy.types.Object) -> None:
    """The engine keys deform bones directly, so it refuses a control rig."""
    if rig.type != "ARMATURE" or rig.pose is None:
        raise SchemaError(f"{rig.name!r} is not an armature")
    for pb in rig.pose.bones:
        if len(pb.constraints):
            raise SchemaError(f"not a lean rig: constraint on {pb.name} (the library keys bones directly; "
                              "it does not drive control rigs)")
    n = len(rig.pose.bones)
    if n > MAX_BONES:
        raise SchemaError(f"not a lean rig: {n} bones (limit {MAX_BONES})")


def make_context(rig: bpy.types.Object, profile: Profile, lean: bool = True) -> RigContext:
    """Everything the engine needs to know about this rig. lean=False skips the lean-rig check: a
    transfer only reads its source, which may be any size."""
    if rig.type != "ARMATURE" or rig.pose is None:
        raise SchemaError(f"{rig.name!r} is not an armature")
    if rig.matrix_world.to_3x3().determinant() < 0:
        raise SchemaError(f"{rig.name!r} is mirrored (its object has a negative scale), which swaps left and right "
                          "and reverses every turn: apply the scale in Blender first")
    if lean:
        check_lean(rig)
    body = load_body(profile.body)
    roles = rigmath.resolve_bones(rig, body, profile)
    return RigContext(rig, body, profile, roles, rigmath.rest_corrections(rig, body, profile, roles),
                      rigmath.rig_height(rig))


def find_rig(name: str | None = None) -> bpy.types.Object:
    """The named armature, or the file's only one."""
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if name:
        match = [o for o in rigs if o.name == name]
        if not match:
            raise SchemaError(f"no armature named {name!r} in this file (found: {', '.join(o.name for o in rigs) or 'none'})")
        return match[0]
    if len(rigs) != 1:
        raise SchemaError(f"expected one armature, found {len(rigs)}: name it ({', '.join(o.name for o in rigs)})")
    return rigs[0]


def _scale(ctx: RigContext, role: str) -> float:
    s = ctx.profile.scale
    own = s.get(role, s.get(base_role(role), 1.0))
    return own if role == "root" else own * s.get("all", 1.0)  # "all" resizes movement, not which way she faces


def _limit(ctx: RigContext, role: str, turn: Turn) -> Matrix:
    """A (scaled) turn as a rotation, inside the profile's angle limits for the role."""
    m = rigmath.turn_matrix(turn)
    lim = ctx.profile.limits.get(role)
    if lim is not None:
        t = rigmath.matrix_turn(m)
        m = rigmath.turn_matrix((min(max(t[0], lim.min[0]), lim.max[0]), min(max(t[1], lim.min[1]), lim.max[1]),
                                 min(max(t[2], lim.min[2]), lim.max[2])))
    return m


def bone_angles(ctx: RigContext, pose: Pose) -> dict[str, tuple[str, Turn]]:
    """Per bone, its role and the angles the pose asks for after the profile's scale (zero for every mapped
    bone the pose leaves alone). The stored angles are scaled, not the rotation: a half turn has no
    "short way" to take half of."""
    out: dict[str, tuple[str, Turn]] = {}
    for role, bones in ctx.roles.bones.items():
        value = pose.get(role)
        if value is None:
            turns: list[Turn] = [(0.0, 0.0, 0.0)] * len(bones)
        elif value.per_bone is not None:
            turns = rigmath.refit(value.per_bone, len(bones))
        else:
            assert value.turn is not None
            turns = rigmath.spread(value.turn, value.taper, len(bones)) if len(bones) > 1 else [value.turn]
        f = _scale(ctx, role)
        for bone, t in zip(bones, turns):
            out[bone] = (role, (t[0] * f, t[1] * f, t[2] * f))
    return out


def bone_turns(ctx: RigContext, pose: Pose) -> dict[str, Matrix]:
    """Per bone, the turn the pose asks for, after the profile's scale and limits."""
    return {bone: _limit(ctx, role, t) for bone, (role, t) in bone_angles(ctx, pose).items()}


def check_steps(ctx: RigContext, clip: str, gesture: Gesture) -> None:
    """Refuse an authored gesture that turns a bone 180 degrees or more between two keys. Keys are stored
    as rotations, which join up the short way: 0 to 270 would play as 0 to -90."""
    if gesture.kind != "authored":
        return  # sampled keys come from the engine, a frame or a few apart
    overrides = ctx.profile.overrides.get(clip, {})
    last: dict[str, tuple[str, Turn]] = {}
    last_frame = 0
    for key in gesture.keys:
        now = bone_angles(ctx, key_pose(gesture, key, overrides))
        for bone, (_role, t) in now.items():
            if bone not in last:
                continue
            step = max(abs(t[c] - last[bone][1][c]) for c in range(3))
            if step >= 180 - 1e-6:
                raise SchemaError(f"clip {clip!r} (gesture {gesture.name}): {bone} turns {step:.0f} degrees between frame "
                                  f"{last_frame} and frame {key.frame}. A turn of 180 or more between two keys plays "
                                  "the short way round: add a key in between")
        last, last_frame = now, key.frame


def check_rotation_modes(rig: bpy.types.Object, ctx: RigContext, clips: list[str]) -> None:
    """Refuse to switch a bone to quaternion keys while a clip this apply does not replace keys it in Euler
    angles: that clip would stop playing."""
    assert rig.pose is not None
    euler = {b for names in ctx.roles.bones.values() for b in names if rig.pose.bones[b].rotation_mode != "QUATERNION"}
    if not euler:
        return
    head, tail = 'pose.bones["', '"].rotation_euler'
    for action in bpy.data.actions:
        if action.name in clips:
            continue
        for fc in action_fcurves(action):
            path = fc.data_path
            if path.startswith(head) and path.endswith(tail) and path[len(head):-len(tail)] in euler:
                raise SchemaError(f"clip {action.name!r} keys {path[len(head):-len(tail)]} in Euler angles; the library keys "
                                  "bones as quaternions, and switching the bone would stop that clip playing. Make "
                                  f"every clip from the library, or convert {action.name!r} to quaternion keys first")


def key_pose(gesture: Gesture, key: Key, overrides: dict[str, Pose]) -> Pose:
    if gesture.kind == "sampled":
        return key.turns or {}
    if key.pose is None:
        return {}
    return {**gesture.poses[key.pose], **overrides.get(key.pose, {})}


def write_action(rig: bpy.types.Object, clip: str, gesture: Gesture, ctx: RigContext) -> bpy.types.Action:
    """Key the gesture as action `clip` and put it on its own muted NLA track, replacing any earlier one.

    The tutor finds clips by action name, and action names are global in a .blend: keep one character
    per file, or a second rig's clips replace the first's.

    An authored gesture's keys are joined by Blender's own Bezier curves on each bone's quaternion, as
    the hand-made clips were. The pose at every key is the same on any rig; between keys the path
    depends a little on the rig's bone axes (tests/gestures/proof_other_rig.py measures it: up to 7.5
    degrees between Orb and a T-pose rig; with straight-line keys it is zero, so it is the curve handles
    and not the rest-pose maths). A sampled gesture is keyed densely and has no such drift.
    """
    anim = rig.animation_data_create()
    old = bpy.data.actions.get(clip)
    if old is not None:
        bpy.data.actions.remove(old)
    for track in [t for t in anim.nla_tracks if t.name == clip]:
        anim.nla_tracks.remove(track)
    arm = rig.data
    assert isinstance(arm, bpy.types.Armature) and rig.pose is not None
    for names in ctx.roles.bones.values():
        for n in names:
            rig.pose.bones[n].rotation_mode = "QUATERNION"
    action = bpy.data.actions.new(clip)
    anim.action = action
    root = rig.pose.bones[ctx.roles.bones["root"][0]]
    root_rest_inv = (rigmath.world_turn(rig) @ rigmath.rest(root.bone)).inverted()
    move = ctx.profile.scale.get("all", 1.0) * ctx.height
    previous: dict[str, Quaternion] = {}
    overrides = ctx.profile.overrides.get(clip, {})
    for key in gesture.keys:
        for bone, turn in bone_turns(ctx, key_pose(gesture, key, overrides)).items():
            pb = rig.pose.bones[bone]
            before, after = ctx.frames[bone]
            q = rigmath.turn_to_local(pb.bone, before @ turn @ after)
            if bone in previous and q.dot(previous[bone]) < 0:
                q.negate()
            previous[bone] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=key.frame)
        root.location = root_rest_inv @ (Vector(key.root) * move)
        root.keyframe_insert("location", frame=key.frame)
    if gesture.kind == "sampled":  # sampled keys were reduced against straight-line interpolation
        for fc in action_fcurves(action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    if gesture.limbs:
        from .limbs import place_limbs, twist_guard
        place_limbs(rig, action, gesture, ctx)
        twist_guard(rig, action, ctx)
    anim.action = None
    track = anim.nla_tracks.new()
    track.name = clip
    track.strips.new(clip, 1, action)
    track.mute = True
    return action


def action_fcurves(action: bpy.types.Action) -> list[bpy.types.FCurve]:
    """Every curve of the action. Blender 5 keeps them in layer > strip > channelbag per slot."""
    out: list[bpy.types.FCurve] = []
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:  # pyright: ignore[reportAttributeAccessIssue]
                out.extend(bag.fcurves)
    return out


def clip_actions(rig: bpy.types.Object) -> dict[str, bpy.types.Action]:
    """The rig's clips: the action on each NLA track's first strip, by track name."""
    out: dict[str, bpy.types.Action] = {}
    if rig.animation_data is not None:
        for track in rig.animation_data.nla_tracks:
            if len(track.strips) and track.strips[0].action is not None:
                out[track.name] = track.strips[0].action
    return out


def reset_pose(rig: bpy.types.Object) -> None:
    assert rig.pose is not None
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0.0, 0.0, 0.0)


def apply_profile(rig: bpy.types.Object, profile: Profile, only: list[str] | None = None,
                  library_dir: Path | None = None) -> ApplyResult:
    """Write the profile's clips onto the rig.

    The profile, the library files and the rig are checked before anything is written. One thing is only
    known while writing: a limb spun by a wrong pole (limbs.twist_guard). Then every clip this call
    wrote is removed again and the error is raised; a clip of the same name from an earlier apply is
    already replaced by then, so the rig is left without those clips, not with a mix of old and new.
    """
    ctx = make_context(rig, profile)
    unknown = [c for c in only or [] if c not in profile.clips]
    if unknown:
        raise SchemaError(f"the profile has no clip named {', '.join(unknown)}")
    clips = [c for c in profile.clips if only is None or c in only]
    gestures = {c: load_gesture(profile.body, profile.clips[c], library_dir) for c in clips}
    for clip, poses in profile.overrides.items():
        g = gestures.get(clip)
        if g is None:
            continue
        if g.kind != "authored":
            raise SchemaError(f"overrides: clip {clip!r} uses a sampled gesture ({g.name}), which has no poses to override")
        for pose in poses:
            if pose not in g.poses:
                raise SchemaError(f"overrides: gesture {g.name!r} (clip {clip!r}) has no pose {pose!r} "
                                  f"(it has: {', '.join(g.poses)})")
    for clip in clips:
        check_steps(ctx, clip, gestures[clip])
    check_rotation_modes(rig, ctx, clips)
    scene = bpy.context.scene
    assert scene is not None
    scene.render.fps = FPS
    anim = rig.animation_data_create()
    written: list[str] = []
    try:
        for clip in clips:
            written.append(clip)
            write_action(rig, clip, gestures[clip], ctx)
    except SchemaError:
        anim.action = None
        for clip in written:
            action = bpy.data.actions.get(clip)
            if action is not None:
                bpy.data.actions.remove(action)
            for track in [t for t in anim.nla_tracks if t.name == clip]:
                anim.nla_tracks.remove(track)
        reset_pose(rig)
        raise
    idle = bpy.data.actions.get("idle")
    if idle is not None:
        anim.action = idle
        scene.frame_start, scene.frame_end = int(idle.frame_range[0]), int(idle.frame_range[1])
    scene.frame_set(scene.frame_start)
    reset_pose(rig)
    return ApplyResult(clips, list(ctx.roles.skipped), len(rig.pose.bones) if rig.pose else 0)
