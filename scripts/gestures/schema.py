"""Load and check the gesture library's files: body types, gestures and character profiles.

Pure Python (no bpy), so it runs outside Blender too. All turns are [x, y, z] degrees, an XYZ Euler
about the armature's axes, relative to the body type's reference pose. Role names carry a side as
".L" / ".R" (.L is the character's left, +X).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
BODIES_DIR = HERE / "bodies"
LIBRARY_DIR = HERE / "library"
STANDARD_CLIPS: tuple[str, ...] = ("idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up")

Vec3 = tuple[float, float, float]
Turn = Vec3


class SchemaError(ValueError):
    """A library file, a profile or a rig does not fit what the engine can use."""


@dataclass
class RoleSpec:
    required: bool = True
    chain: bool = False
    sided: bool = False


@dataclass
class LimbSpec:
    """bend: which way the joint goes (the character's axes) on a rig whose limb is dead straight at rest."""
    upper: str
    lower: str
    bend: Vec3 = (0.0, -1.0, 0.0)


@dataclass
class Body:
    name: str
    roles: dict[str, RoleSpec]
    reference: dict[str, Vec3]
    limbs: dict[str, LimbSpec]

    def sided_roles(self) -> list[str]:
        out: list[str] = []
        for name, spec in self.roles.items():
            out += [f"{name}.L", f"{name}.R"] if spec.sided else [name]
        return out

    def spec(self, role: str) -> RoleSpec:
        return self.roles[base_role(role)]


@dataclass
class RoleTurn:
    """One role's value in a pose: a turn; on a chain, a turn spread with a taper, or one turn per bone."""
    turn: Turn | None = None
    taper: float = 1.0
    per_bone: list[Turn] | None = None


Pose = dict[str, RoleTurn]


@dataclass
class Key:
    frame: int
    pose: str | None = None
    root: Vec3 = (0.0, 0.0, 0.0)
    turns: Pose | None = None


@dataclass
class LimbKey:
    frame: int
    weight: float
    offset: Vec3 = (0.0, 0.0, 0.0)


@dataclass
class Gesture:
    name: str
    body: str
    kind: str = "authored"
    loop: bool = False
    fps: int = 24
    poses: dict[str, Pose] = field(default_factory=dict)
    keys: list[Key] = field(default_factory=list)
    limbs: dict[str, list[LimbKey]] = field(default_factory=dict)


@dataclass
class Limit:
    min: Vec3
    max: Vec3


@dataclass
class PoleSpec:
    """Where a limb's joint points while its end is placed. angle in degrees; offset is the pole's
    position from the joint in limb lengths, written for .L (x mirrored for .R). None: worked out from the rig."""
    angle: float | None = None
    offset: Vec3 | None = None


@dataclass
class Profile:
    character: str
    body: str
    rig: str
    bones: dict[str, list[str]]
    clips: dict[str, str]
    scale: dict[str, float] = field(default_factory=dict)
    limits: dict[str, Limit] = field(default_factory=dict)
    rest_correction: dict[str, Turn] = field(default_factory=dict)
    pole: dict[str, PoleSpec] = field(default_factory=dict)
    overrides: dict[str, dict[str, Pose]] = field(default_factory=dict)


def base_role(role: str) -> str:
    return role[:-2] if role.endswith((".L", ".R")) else role


def _vec(value: object, what: str) -> Vec3:
    if not (isinstance(value, (list, tuple)) and len(value) == 3 and all(isinstance(v, (int, float)) for v in value)):
        raise SchemaError(f"{what}: expected three numbers, got {value!r}")
    return (float(value[0]), float(value[1]), float(value[2]))


def _read(path: Path) -> dict:
    if not path.exists():
        raise SchemaError(f"no such file: {path}")
    try:
        doc = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise SchemaError(f"{path}: not valid JSON ({e})") from e
    if not isinstance(doc, dict):
        raise SchemaError(f"{path}: expected an object")
    return doc


def load_body(name: str) -> Body:
    path = BODIES_DIR / f"{name}.json"
    if not path.exists():
        known = sorted(p.stem for p in BODIES_DIR.glob("*.json"))
        raise SchemaError(f"unknown body type {name!r} (known: {', '.join(known)})")
    doc = _read(path)
    roles = {r: RoleSpec(bool(s.get("required", True)), bool(s.get("chain", False)), bool(s.get("sided", False)))
             for r, s in doc["roles"].items()}
    limbs = {k: LimbSpec(v["upper"], v["lower"], _vec(v.get("bend", [0, -1, 0]), f"{path}: limb {k} bend"))
             for k, v in doc.get("limbs", {}).items()}
    body = Body(doc["name"], roles, {}, limbs)
    known_roles = set(body.sided_roles())
    for role, d in doc.get("reference", {}).items():
        if role not in known_roles:
            raise SchemaError(f"{path}: reference names unknown role {role!r}")
        body.reference[role] = _vec(d, f"{path}: reference {role}")
    for limb, spec in body.limbs.items():
        for r in (spec.upper, spec.lower):
            if r not in roles or not roles[r].sided:
                raise SchemaError(f"{path}: limb {limb!r} needs sided roles, got {r!r}")
    return body


def _role_turn(value: object, role: str, body: Body, what: str) -> RoleTurn:
    if role not in body.sided_roles():
        raise SchemaError(f"{what}: unknown role {role!r} for body type {body.name}")
    chain = body.spec(role).chain
    if isinstance(value, dict):
        if not chain:
            raise SchemaError(f"{what}: {role} is not a chain, so it takes a plain turn, not a spread")
        return RoleTurn(_vec(value.get("turn"), f"{what}: {role}"), float(value.get("taper", 1.0)))
    if isinstance(value, list) and value and isinstance(value[0], (list, tuple)):
        if not chain:
            raise SchemaError(f"{what}: {role} is not a chain, so it takes one turn, not a list")
        return RoleTurn(per_bone=[_vec(v, f"{what}: {role}") for v in value])
    return RoleTurn(_vec(value, f"{what}: {role}"))


def _pose(doc: object, body: Body, what: str) -> Pose:
    if not isinstance(doc, dict):
        raise SchemaError(f"{what}: expected an object of role: turn")
    return {role: _role_turn(v, role, body, what) for role, v in doc.items()}


def load_gesture(body: str, name: str, library_dir: Path | None = None) -> Gesture:
    path = gesture_path(body, name, library_dir)
    try:
        return _load_gesture(path, body, name)
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise SchemaError(f"{path}: malformed gesture ({type(e).__name__}: {e})") from e


def _load_gesture(path: Path, body: str, name: str) -> Gesture:
    doc = _read(path)
    b = load_body(body)
    if doc.get("body") != body:
        raise SchemaError(f"{path}: body is {doc.get('body')!r} but the file is in the {body} library")
    kind = doc.get("kind", "authored")
    if kind not in ("authored", "sampled"):
        raise SchemaError(f"{path}: kind must be authored or sampled, got {kind!r}")
    g = Gesture(str(doc.get("name", name)), body, kind, bool(doc.get("loop", False)), int(doc.get("fps", 24)))
    g.poses = {p: _pose(v, b, f"{path}: pose {p}") for p, v in doc.get("poses", {}).items()}
    last = 0
    for i, k in enumerate(doc.get("keys", [])):
        frame = int(k["frame"])
        if frame <= last:
            raise SchemaError(f"{path}: key {i}: frame {frame} does not come after frame {last}")
        last = frame
        key = Key(frame, k.get("pose"), _vec(k.get("root", [0, 0, 0]), f"{path}: key {i} root"))
        if kind == "sampled":
            if "turns" not in k:
                raise SchemaError(f"{path}: key {i}: a sampled gesture's keys need turns")
            key.turns = _pose(k["turns"], b, f"{path}: key {i}")
        elif key.pose is not None and key.pose not in g.poses:
            raise SchemaError(f"{path}: key {i} uses pose {key.pose!r}, which the file does not define")
        g.keys.append(key)
    if not g.keys:
        raise SchemaError(f"{path}: a gesture needs at least one key")
    for limb, keys in doc.get("limbs", {}).items():
        if limb not in b.limbs:
            raise SchemaError(f"{path}: unknown limb {limb!r} for body type {body}")
        g.limbs[limb] = [LimbKey(int(k["frame"]), float(k["weight"]), _vec(k.get("offset", [0, 0, 0]), f"{path}: limb {limb}"))
                         for k in keys]
    return g


def _dump_turn(rt: RoleTurn) -> object:
    if rt.per_bone is not None:
        return [list(t) for t in rt.per_bone]
    assert rt.turn is not None
    return {"turn": list(rt.turn), "taper": rt.taper} if rt.taper != 1.0 else list(rt.turn)


def gesture_path(body: str, name: str, library_dir: Path | None = None) -> Path:
    return (library_dir or LIBRARY_DIR) / body / f"{name}.json"


def check_new(body: str, name: str, library_dir: Path | None, force: bool) -> None:
    """For the commands that add to the library: refuse to replace a gesture unless told to."""
    path = gesture_path(body, name, library_dir)
    if path.exists() and not force:
        raise SchemaError(f"{path} already exists: give --as another name, or pass --force to replace it")


def save_gesture(g: Gesture, library_dir: Path | None = None) -> Path:
    """Write a gesture into the library (replacing one of the same name), one pose and one key per line so
    the files read and diff well."""
    j = json.dumps
    lines = [f' "name": {j(g.name)}, "body": {j(g.body)}, "kind": {j(g.kind)}, "loop": {j(g.loop)}, "fps": {g.fps}']
    if g.kind == "authored":
        poses = [f'  {j(p)}: {j({r: _dump_turn(t) for r, t in pose.items()})}' for p, pose in g.poses.items()]
        lines.append(' "poses": {\n' + ",\n".join(poses) + "\n }")
    keys = []
    for k in g.keys:
        d: dict = {"frame": k.frame}
        if g.kind == "authored":
            d["pose"] = k.pose
        d["root"] = list(k.root)
        if k.turns is not None:
            d["turns"] = {r: _dump_turn(t) for r, t in k.turns.items()}
        keys.append("  " + j(d))
    lines.append(' "keys": [\n' + ",\n".join(keys) + "\n ]")
    if g.limbs:
        limbs = [f'  {j(limb)}: {j([{"frame": k.frame, "weight": k.weight, "offset": list(k.offset)} for k in ks])}'
                 for limb, ks in g.limbs.items()]
        lines.append(' "limbs": {\n' + ",\n".join(limbs) + "\n }")
    path = gesture_path(g.body, g.name, library_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{\n" + ",\n".join(lines) + "\n}\n")
    return path


PROFILE_KEYS = ("character", "body", "rig", "about", "bones", "clips", "scale", "limits", "rest_correction", "pole",
                "overrides")


def load_profile(path: Path) -> Profile:
    try:
        return _load_profile(path)
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise SchemaError(f"{path}: malformed profile ({type(e).__name__}: {e})") from e


def _load_profile(path: Path) -> Profile:
    doc = _read(path)
    extra = [k for k in doc if k not in PROFILE_KEYS]
    if extra:
        raise SchemaError(f"{path}: unknown key(s) {', '.join(extra)} (known: {', '.join(PROFILE_KEYS)})")
    for need in ("character", "body", "rig", "bones", "clips"):
        if need not in doc:
            raise SchemaError(f"{path}: missing {need!r}")
    body = load_body(doc["body"])
    roles = set(body.sided_roles())

    def known(role: str, where: str, allow: tuple[str, ...] = ()) -> None:
        if role not in roles and role not in allow:
            raise SchemaError(f"{path}: {where} names unknown role {role!r} for body type {body.name}")

    bones: dict[str, list[str]] = {}
    for role, value in doc["bones"].items():
        known(role, "bones")
        names = [value] if isinstance(value, str) else list(value)
        if len(names) != 1 and not body.spec(role).chain:
            raise SchemaError(f"{path}: bones: {role} is not a chain, so it maps to one bone, not {names}")
        bones[role] = names
    owner: dict[str, str] = {}
    for role, names in bones.items():
        for n in names:
            if n in owner:
                raise SchemaError(f"{path}: bones: {n} is mapped to both {owner[n]} and {role}")
            owner[n] = role
    clips = {str(k): str(v) for k, v in doc["clips"].items()}
    missing = [c for c in STANDARD_CLIPS if c not in clips]
    if missing:
        raise SchemaError(f"{path}: clips lacks the standard clip(s): {', '.join(missing)}")
    p = Profile(str(doc["character"]), body.name, str(doc["rig"]), bones, clips)
    for role, s in doc.get("scale", {}).items():
        known(role, "scale", allow=("all", *body.roles))
        p.scale[role] = float(s)
    for role, lim in doc.get("limits", {}).items():
        known(role, "limits")
        p.limits[role] = Limit(_vec(lim["min"], f"{path}: limits {role}"), _vec(lim["max"], f"{path}: limits {role}"))
    for role, t in doc.get("rest_correction", {}).items():
        known(role, "rest_correction")
        p.rest_correction[role] = _vec(t, f"{path}: rest_correction {role}")
    for limb, angle in doc.get("pole", {}).items():
        if limb not in body.limbs:
            raise SchemaError(f"{path}: pole names unknown limb {limb!r} for body type {body.name}")
        if isinstance(angle, dict):
            off = angle.get("offset")
            p.pole[limb] = PoleSpec(None if angle.get("angle") is None else float(angle["angle"]),
                                    None if off is None else _vec(off, f"{path}: pole {limb}"))
        else:
            p.pole[limb] = PoleSpec(float(angle))
    for clip, poses in doc.get("overrides", {}).items():
        if clip not in clips:
            raise SchemaError(f"{path}: overrides names clip {clip!r}, which clips does not list")
        p.overrides[clip] = {name: _pose(v, body, f"{path}: override {clip}.{name}") for name, v in poses.items()}
    return p
