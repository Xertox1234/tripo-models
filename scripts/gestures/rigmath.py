"""Rig maths for the gesture library.

A gesture's turn T for a bone is a rotation about the armature's axes, carried along by the bone's
parent, on top of the body type's reference pose: on a rig whose rest pose IS the reference pose, the
bone's local rotation is R^-1 . T . R (R = its rest orientation in armature space), so bone roll and
axis conventions do not matter.

A rig with another rest pose is first brought to the reference pose. Each role has a local correction
C (rest_corrections); K is C accumulated down the skeleton (K[bone] = K[parent] . C[bone]), i.e. how
the bone is turned in the reference pose. The pose the gesture asks for is "the reference rig's motion
on top of that", which per bone is

    local = R^-1 . (K[parent]^-1 . T . K[bone]) . R

(bone_frames gives the two sides). Reading a clip back out is the same equation solved for T.

"The armature's axes" means the character's: +Z up, facing -Y. An imported skeleton is often built
Y-up inside an object rotated to stand it upright, so directions, turns and root movement are taken
through the object's rotation W (world_turn); for our own rigs W is the identity.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

from .schema import Body, LimbSpec, Profile, SchemaError, Turn


@dataclass
class RoleMap:
    """Which of the rig's bones play each role. skipped: optional roles the profile gives no bone."""
    bones: dict[str, list[str]] = field(default_factory=dict)
    skipped: list[str] = field(default_factory=list)


def turn_matrix(t: Turn) -> Matrix:
    return Euler([math.radians(d) for d in t], "XYZ").to_matrix()


def matrix_turn(m: Matrix, near: Turn | None = None) -> Turn:
    """The XYZ Euler turn in degrees; with `near`, the solution closest to it (so keys do not jump by 360)."""
    if near is None:
        e = m.to_euler("XYZ")
    else:
        e = m.to_euler("XYZ", Euler([math.radians(d) for d in near], "XYZ"))
    return (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))


def world_turn(rig: bpy.types.Object) -> Matrix:
    """The armature object's rotation: from the armature's own axes to the character's (world) axes."""
    return rig.matrix_world.to_3x3().normalized()


def rest(bone: bpy.types.Bone) -> Matrix:
    return bone.matrix_local.to_3x3()


def turn_to_local(bone: bpy.types.Bone, turn: Matrix) -> Quaternion:
    r = rest(bone)
    return (r.inverted() @ turn @ r).to_quaternion()


def local_to_turn(bone: bpy.types.Bone, q: Quaternion) -> Matrix:
    r = rest(bone)
    return r @ q.to_matrix() @ r.inverted()


def resolve_bones(rig: bpy.types.Object, body: Body, profile: Profile) -> RoleMap:
    arm = _armature(rig)
    out = RoleMap()
    for role in body.sided_roles():
        names = profile.bones.get(role)
        if not names:
            if body.spec(role).required:
                raise SchemaError(f"the profile maps no bone to the required role {role!r} ({body.name})")
            out.skipped.append(role)
            continue
        for n in names:
            if n not in arm.bones:
                raise SchemaError(f"role {role!r} is mapped to bone {n!r}, which rig {rig.name!r} does not have")
        out.bones[role] = list(names)
    return out


def rest_corrections(rig: bpy.types.Object, body: Body, profile: Profile, roles: RoleMap) -> dict[str, Matrix]:
    """Per role, the turn from this rig's rest pose to the body type's reference pose.

    Walks the bones parent first. D[bone] is how the bone is turned (armature space) once every
    correction above it is applied; a bone with a reference direction r and rest direction d gets the
    shortest turn C with D[parent] . C . d = r. A profile's rest_correction replaces the computed C
    (a direction cannot fix a twist about the bone's own length).
    """
    arm = _armature(rig)
    w = world_turn(rig)
    role_of = {names[0]: role for role, names in roles.bones.items() if len(names) == 1}
    out: dict[str, Matrix] = {role: Matrix.Identity(3) for role in roles.bones}
    turned: dict[str, Matrix] = {}
    for bone in arm.bones:  # parents come before their children
        parent = turned[bone.parent.name] if bone.parent else Matrix.Identity(3)
        role = role_of.get(bone.name)
        c = Matrix.Identity(3)
        if role is not None:
            if role in profile.rest_correction:
                c = turn_matrix(profile.rest_correction[role])
            elif role in body.reference:
                d = (w @ (bone.tail_local - bone.head_local)).normalized()
                want = parent.inverted() @ Vector(body.reference[role]).normalized()
                c = d.rotation_difference(want).to_matrix()
            out[role] = c
        turned[bone.name] = parent @ c
    return out


def refit(per_bone: list[Turn], n: int) -> list[Turn]:
    """A bone-by-bone chain pose for a chain of n bones. Each listed turn covers an equal share of the
    chain's length; a chain of another length takes, per bone, the turns over its own share, so the tip
    ends up bent about as far."""
    m = len(per_bone)
    if m == n:
        return list(per_bone)
    out: list[Turn] = []
    for i in range(n):
        lo, hi = i * m / n, (i + 1) * m / n
        acc = [0.0, 0.0, 0.0]
        for j, t in enumerate(per_bone):
            share = max(0.0, min(hi, j + 1) - max(lo, j))
            for c in range(3):
                acc[c] += t[c] * share
        out.append((acc[0], acc[1], acc[2]))
    return out


def bone_frames(rig: bpy.types.Object, roles: RoleMap, corrections: dict[str, Matrix]) -> dict[str, tuple[Matrix, Matrix]]:
    """Per mapped bone, (W^-1 . K[parent]^-1, K[bone] . W): what goes either side of a gesture turn to give
    the bone's turn in the armature's own axes. See the module note."""
    arm = _armature(rig)
    w = world_turn(rig)
    w_inv = w.inverted()
    role_of = {names[0]: role for role, names in roles.bones.items() if len(names) == 1}
    mapped = {b for names in roles.bones.values() for b in names}
    k: dict[str, Matrix] = {}
    out: dict[str, tuple[Matrix, Matrix]] = {}
    for bone in arm.bones:  # parents come before their children
        above = k[bone.parent.name] if bone.parent else Matrix.Identity(3)
        role = role_of.get(bone.name)
        k[bone.name] = above @ corrections[role] if role is not None else above
        if bone.name in mapped:
            out[bone.name] = (w_inv @ above.inverted(), k[bone.name] @ w)
    return out


def spread(turn: Turn, taper: float, n: int) -> list[Turn]:
    """Split a total turn over a chain of n bones; taper > 1 puts more at the tip."""
    w = [(i + 1) ** (taper - 1) for i in range(n)]
    s = sum(w)
    return [(turn[0] * wi / s, turn[1] * wi / s, turn[2] * wi / s) for wi in w]


def rig_height(rig: bpy.types.Object) -> float:
    """Top to bottom of the skeleton in its rest pose, in the armature's own units (measured along world up)."""
    w = world_turn(rig)
    zs = [(w @ p).z for b in _armature(rig).bones for p in (b.head_local, b.tail_local)]
    return max(zs) - min(zs)


def limb_length(rig: bpy.types.Object, roles: RoleMap, limb: LimbSpec, side: str) -> float:
    arm = _armature(rig)
    return sum(arm.bones[roles.bones[f"{r}.{side}"][0]].length for r in (limb.upper, limb.lower))


def _armature(rig: bpy.types.Object) -> bpy.types.Armature:
    if rig.type != "ARMATURE":
        raise SchemaError(f"{rig.name!r} is not an armature")
    data = rig.data
    assert isinstance(data, bpy.types.Armature)
    return data
