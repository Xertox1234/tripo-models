"""Pose helpers and the key writer for stage 8 (clips), shared by every clip template.

Poses for bipeds are written in world terms, so bone rolls don't matter. The character faces -Y,
up is +Z, `.L` is his own left (+X). A bone's turn is given in the rest pose and rides on its
parent's pose:
- `t((axis, degrees), ...)`: turns about world axes, applied in order.
- `arm(side, upper, fore, hand)`: the directions the upper arm, forearm and hand point, written for
  the left arm (x is mirrored for "R"). The rest directions come from the rig itself.
- `squat(deg)`: bends both knees with the feet kept flat, and returns the root offset that keeps
  the feet where they were (leg lengths from the rig).
- `loc(x, y, z)`: a root offset in metres for the template's reference character, scaled to this one.
Quadruped templates key bone-local Euler turns in degrees instead (mode "euler").

Built from the hand-written make_clips.py of Joe, Alto2, Orb2 and Shard2 (2026-12-13).
"""
import math
from typing import Any, cast

import bpy
from mathutils import Euler, Quaternion, Vector

Pose = dict[str, Any]
Loc = tuple[float, float, float]
Key = tuple[int, Pose, Loc]  # frame, turns, root location

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rig_height(rig: bpy.types.Object) -> float:
    arm = cast(bpy.types.Armature, rig.data)
    return max(max(b.head_local.z, b.tail_local.z) for b in arm.bones)


class Poser:
    """Pose helpers bound to one rig. `ref_height` is the height of the character the template
    was written for; root offsets given with loc() scale by height / ref_height."""

    X, Y, Z = X, Y, Z

    def __init__(self, rig: bpy.types.Object, ref_height: float) -> None:
        arm = cast(bpy.types.Armature, rig.data)
        bones = arm.bones
        self.height = rig_height(rig)
        s = self.height / ref_height
        self.s = 1.0 if abs(s - 1.0) < 0.005 else s  # the template's own character: exact
        self.arm_rest: dict[str, Vector] = {}
        for b in ("upper_arm", "forearm", "hand"):
            bb = bones.get(f"{b}.L")
            if bb is not None:
                self.arm_rest[b] = (bb.tail_local - bb.head_local)
        th, sh = bones.get("thigh.L"), bones.get("shin.L")
        # vertical extents: the knee bend keeps the feet flat on the floor
        self.thigh_len = (th.head_local.z - th.tail_local.z) if th else 0.0
        self.shin_len = (sh.head_local.z - sh.tail_local.z) if sh else 0.0

    # ---- helpers used by templates ----
    @staticmethod
    def t(*turns: tuple[Vector, float]) -> Quaternion:
        q = Quaternion()
        for axis, deg in turns:
            q = Quaternion(axis, math.radians(deg)) @ q
        return q

    def arm(self, side: str, upper: tuple[float, float, float], fore: tuple[float, float, float],
            hand: tuple[float, float, float] | None = None) -> Pose:
        m = 1.0 if side == "L" else -1.0
        out: Pose = {}
        parent = Quaternion()
        for bone, want in (("upper_arm", upper), ("forearm", fore), ("hand", hand or fore)):
            rest = self.arm_rest[bone].copy()
            rest.x *= m
            target = Vector((want[0] * m, want[1], want[2]))
            local_target = parent.inverted() @ target  # the direction in the parent's posed frame
            q = rest.rotation_difference(local_target)
            out[f"{bone}.{side}"] = q
            parent = parent @ q
        return out

    def arms(self, upper: tuple[float, float, float], fore: tuple[float, float, float],
             hand: tuple[float, float, float] | None = None) -> Pose:
        return {**self.arm("L", upper, fore, hand), **self.arm("R", upper, fore, hand)}

    def squat(self, deg: float) -> tuple[Pose, Loc]:
        a = math.radians(deg)
        pose: Pose = {}
        for s in "LR":
            pose[f"thigh.{s}"] = self.t((X, -deg))
            pose[f"shin.{s}"] = self.t((X, 2 * deg))
            pose[f"foot.{s}"] = self.t((X, -deg))
        drop = (self.thigh_len + self.shin_len) * (1 - math.cos(a))
        back = (self.thigh_len - self.shin_len) * math.sin(a)
        return pose, (0.0, back, -drop)

    @staticmethod
    def merge(*poses: Pose) -> Pose:
        out: Pose = {}
        for p in poses:
            out.update(p)
        return out

    def loc(self, x: float, y: float, z: float) -> Loc:
        if self.s == 1.0:
            return (x, y, z)
        return (x * self.s, y * self.s, z * self.s)


def scale_quat(q: Quaternion, amp: float) -> Quaternion:
    if amp == 1.0:
        return q
    return Quaternion().slerp(q, amp)


def write_clips(rig: bpy.types.Object, clips: dict[str, list[Key]], mode: str,
                tempo: float = 1.0, amplitude: float = 1.0, bounce: float = 1.0) -> None:
    """One action per clip, each on its own muted NLA track of the same name (the glTF exporter
    writes every action). mode "world": poses are world-axis quaternions (bipeds); "euler":
    bone-local Euler degrees (quadrupeds). tempo > 1 slows a clip, amplitude scales every turn,
    bounce scales vertical root motion."""
    scene = bpy.context.scene
    assert scene is not None and rig.pose is not None
    scene.render.fps = 24
    arm_data = cast(bpy.types.Armature, rig.data)
    anim = rig.animation_data_create()
    rest_rot = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}
    unknown = {n for keys in clips.values() for _f, pose, _l in keys for n in pose} - set(rest_rot)
    if unknown:  # optional parts (ears, tail) of the template's own character: skipped
        print(f"[clips] this rig has no {sorted(unknown)}: their keys are skipped", flush=True)
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for name, keys in clips.items():
        old = bpy.data.actions.get(name)
        if old:
            bpy.data.actions.remove(old)
        for track in [tr for tr in anim.nla_tracks if tr.name == name]:
            anim.nla_tracks.remove(track)
        anim.action = bpy.data.actions.new(name)
        previous: dict[str, Quaternion] = {}
        for frame, pose, loc in keys:
            f = frame if tempo == 1.0 else 1 + round((frame - 1) * tempo)
            for pb in rig.pose.bones:
                if mode == "world":
                    world = pose.get(pb.name, Quaternion())
                    if amplitude != 1.0 and pb.name != "root":
                        world = scale_quat(world, amplitude)
                    r = rest_rot[pb.name]
                    q = (r.inverted() @ world.to_matrix() @ r).to_quaternion()
                else:
                    deg = pose.get(pb.name, (0, 0, 0))
                    k = amplitude if pb.name != "root" else 1.0
                    q = Euler([math.radians(d * k) for d in deg], "XYZ").to_quaternion()
                if pb.name in previous and q.dot(previous[pb.name]) < 0:
                    q.negate()
                previous[pb.name] = q
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f)
            root = rig.pose.bones["root"]
            lx, ly, lz = loc
            root.location = Vector((lx, ly, lz * bounce if bounce != 1.0 else lz))
            root.keyframe_insert("location", frame=f)
        action = anim.action
        anim.action = None
        track = anim.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)
        track.mute = True
        print(f"[clips] {name}: frames 1-{int(action.frame_range[1])}, {len(keys)} keys", flush=True)


def finish(rig: bpy.types.Object) -> int:
    """Leave idle active at rest; returns idle's last frame."""
    scene = bpy.context.scene
    assert scene is not None and rig.pose is not None
    anim = rig.animation_data_create()
    anim.action = bpy.data.actions["idle"]
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    end = int(anim.action.frame_range[1])
    scene.frame_start, scene.frame_end = 1, end
    scene.frame_set(1)
    return end


def ik_pass(rig: bpy.types.Object, ik: dict[str, list[tuple[int, float, dict[str, tuple[float, float, float]]]]],
            legs: dict[str, tuple[str, str, str, float, float]]) -> None:
    """Planted feet for clips where the body moves over them (quadrupeds): add IK helper bones and
    constraints, key influence and target offsets per clip, bake, then remove every helper.
    legs: name -> (bone, pole helper, IK helper, pole offset in Y, pole angle in degrees).
    ik: clip -> [(frame, influence, {leg: world offset of the target from rest, x mirrored for .R})]."""
    scene = bpy.context.scene
    vl = bpy.context.view_layer
    assert scene is not None and vl is not None and rig.pose is not None
    anim = rig.animation_data_create()
    arm = cast(bpy.types.Armature, rig.data)
    vl.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    helpers: list[str] = []
    for _leg, (bone, pole, ikb, pole_dy, _ang) in legs.items():
        for s in ("L", "R"):
            eb_src = arm.edit_bones[f"{bone}.{s}"]
            for name, at in ((f"{ikb}.{s}", eb_src.tail.copy()),
                             (f"{pole}.{s}", (eb_src.head + Vector((0, pole_dy, 0))).copy())):
                eb = arm.edit_bones.new(name)
                eb.head, eb.tail = at, at + Vector((0, 0.05, 0))
                eb.roll = 0
                eb.use_deform = False
                helpers.append(name)
    bpy.ops.object.mode_set(mode="POSE")
    for _leg, (bone, pole, ikb, _dy, pole_deg) in legs.items():
        for s in ("L", "R"):
            con = cast(bpy.types.KinematicConstraint, rig.pose.bones[f"{bone}.{s}"].constraints.new("IK"))
            con.name = "IK"
            con.target, con.subtarget = rig, f"{ikb}.{s}"
            con.pole_target, con.pole_subtarget = rig, f"{pole}.{s}"
            con.pole_angle = math.radians(pole_deg)
            con.chain_count = 2
            con.influence = 0.0
    for name, ikeys in ik.items():
        action = bpy.data.actions[name]
        anim.action = action
        for frame, infl, targets in ikeys:
            for leg, (bone, _pole, ikb, _dy, _ang) in legs.items():
                for s in ("L", "R"):
                    con = rig.pose.bones[f"{bone}.{s}"].constraints["IK"]
                    con.influence = infl
                    con.keyframe_insert("influence", frame=frame)
                    off = targets.get(leg, (0.0, 0.0, 0.0))
                    tb = rig.pose.bones[f"{ikb}.{s}"]
                    tb.location = Vector((off[0] if s == "L" else -off[0], off[1], off[2]))
                    tb.keyframe_insert("location", frame=frame)
        f0, f1 = (int(v) for v in action.frame_range)
        bpy.ops.pose.select_all(action="SELECT")
        bpy.ops.nla.bake(frame_start=f0, frame_end=f1, only_selected=True, visual_keying=True,
                         clear_constraints=False, use_current_action=True, bake_types={"POSE"})
        print(f"[clips] {name}: IK baked frames {f0}-{f1}", flush=True)
    for pb in rig.pose.bones:
        for con in list(pb.constraints):
            pb.constraints.remove(con)
    removed = 0
    for action in bpy.data.actions:  # Blender 5: curves live in layer > strip > channelbag per slot
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:  # pyright: ignore[reportAttributeAccessIssue]
                    for fc in [fc for fc in bag.fcurves if "constraints[" in fc.data_path
                               or any(f'"{h}"' in fc.data_path for h in helpers)]:
                        bag.fcurves.remove(fc)
                        removed += 1
    print(f"[clips] removed {removed} helper curves", flush=True)
    bpy.ops.object.mode_set(mode="EDIT")
    for h in helpers:
        arm.edit_bones.remove(arm.edit_bones[h])
    bpy.ops.object.mode_set(mode="OBJECT")
    worst = 0.0
    for name in ik:
        anim.action = bpy.data.actions[name]
        f0, f1 = (int(v) for v in anim.action.frame_range)
        for f in range(f0, f1 + 1, 3):
            scene.frame_set(f)
            for b in ("upper_arm", "forearm", "thigh", "shin"):
                for s in ("L", "R"):
                    q = rig.pose.bones[f"{b}.{s}"].rotation_quaternion
                    twist = abs(math.degrees(2 * math.atan2(q.y, q.w)))
                    worst = max(worst, min(twist, 360 - twist))
    print(f"[clips] worst leg twist in IK clips: {worst:.1f} deg", flush=True)
    assert worst < 30, f"IK spun a leg bone {worst:.0f} deg about its axis: check the pole angles"
