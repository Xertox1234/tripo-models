"""Schema: body types load, and bad gesture and profile files are rejected by name."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from gestures.schema import (STANDARD_CLIPS, LimbSpec, SchemaError, load_body, load_gesture,  # noqa: E402
                             load_profile, save_gesture)

assert STANDARD_CLIPS == ("idle", "wave", "think", "point", "nod", "happy_hop", "turn_point_up")
b = load_body("biped")
q = load_body("quadruped")
assert "shoulder.L" in b.sided_roles() and "fingers.R" in b.sided_roles() and "torso" in b.sided_roles()
assert "torso.L" not in b.sided_roles()
assert b.roles["fingers"].chain and not b.roles["fingers"].required
assert b.roles["torso"].required and not b.roles["torso"].sided
assert abs(sum(c * c for c in b.reference["shoulder.L"]) - 1) < 1e-3
assert b.reference["shoulder.R"][0] == -b.reference["shoulder.L"][0]
assert b.limbs["leg"] == LimbSpec("leg", "knee")
assert q.limbs["front"] == LimbSpec("upper_arm", "forearm", (0, 1, 0)) and q.limbs["back"].bend == (0, -1, 0) and q.reference == {}
assert q.roles["tail"].chain and q.roles["ear"].chain and q.roles["ear"].sided

tmp = Path(tempfile.mkdtemp())
GOOD = {"name": "g", "body": "quadruped", "kind": "authored", "loop": False, "fps": 24,
        "poses": {"paw_up": {"upper_arm.L": [-80, 0, -48], "tail": {"turn": [12, 0, 0], "taper": 1.6},
                             "ear.L": [[1, 0, 0], [2, 0, 0]]}},
        "keys": [{"frame": 1, "pose": None, "root": [0, 0, 0]}, {"frame": 12, "pose": "paw_up", "root": [0, 0, 0.1]}],
        "limbs": {"front": [{"frame": 1, "weight": 1, "offset": [0, 0, 0]}]}}
PROFILE = {"character": "t", "body": "biped", "rig": "Rig", "bones": {"torso": "torso", "fingers.L": ["f0", "f1"]},
           "clips": {c: c for c in STANDARD_CLIPS}}


def gesture(doc: dict):
    (tmp / "quadruped").mkdir(exist_ok=True)
    (tmp / "quadruped" / "g.json").write_text(json.dumps(doc))
    return load_gesture("quadruped", "g", library_dir=tmp)


def profile(doc: dict):
    p = tmp / "profile.json"
    p.write_text(json.dumps(doc))
    return load_profile(p)


def changed(doc: dict, path: list, value) -> dict:
    out = json.loads(json.dumps(doc))
    node = out
    for k in path[:-1]:
        node = node[k]
    if value is ...:
        del node[path[-1]]
    else:
        node[path[-1]] = value
    return out


g = gesture(GOOD)
assert g.keys[1].pose == "paw_up" and g.keys[1].root == (0, 0, 0.1) and g.limbs["front"][0].weight == 1
assert g.poses["paw_up"]["tail"].taper == 1.6 and g.poses["paw_up"]["upper_arm.L"].turn == (-80, 0, -48)
assert g.poses["paw_up"]["ear.L"].per_bone == [(1, 0, 0), (2, 0, 0)]
p = profile(PROFILE)
assert p.bones["fingers.L"] == ["f0", "f1"] and p.bones["torso"] == ["torso"] and p.scale == {} and p.pole == {}

pp = profile(dict(PROFILE, pole={"leg": 90})).pole["leg"]
assert pp.angle == 90 and pp.offset is None
pp = profile(dict(PROFILE, pole={"leg": {"angle": -90, "offset": [0, 0.9, 0]}})).pole["leg"]
assert pp.angle == -90 and pp.offset == (0, 0.9, 0)

# save then load gives the same gesture
g.name = "g2"
path = save_gesture(g, library_dir=tmp)
assert path == tmp / "quadruped" / "g2.json" and load_gesture("quadruped", "g2", library_dir=tmp) == g

BAD_GESTURES = [
    (changed(GOOD, ["poses", "paw_up", "elbow.X"], [1, 2, 3]), "elbow.X"),          # unknown role
    (changed(GOOD, ["poses"], {}), "paw_up"),                                        # key names a missing pose
    (changed(GOOD, ["keys", 1, "frame"], 1), "frame"),                               # frames not increasing
    (changed(GOOD, ["limbs"], {"wing": []}), "wing"),                                # unknown limb
    (changed(GOOD, ["kind"], "sampled"), "turns"),                                   # sampled keys need turns
    (changed(GOOD, ["poses", "paw_up", "head"], {"turn": [1, 0, 0], "taper": 2}), "head"),  # spread on a plain role
    (changed(GOOD, ["body"], "biped"), "body"),                                      # file is in the wrong folder
]
for bad, word in BAD_GESTURES:
    try:
        gesture(bad)
        raise AssertionError(f"accepted a gesture that should fail on {word}")
    except SchemaError as e:
        assert word in str(e), (word, str(e))

BAD_PROFILES = [
    (changed(PROFILE, ["clips", "nod"], ...), "nod"),                                # a standard clip is missing
    (changed(PROFILE, ["bones", "torso"], ["a", "b"]), "torso"),                     # bone list on a plain role
    (changed(PROFILE, ["bones", "wing.L"], "w"), "wing.L"),                          # unknown role
    (changed(PROFILE, ["body"], "octopus"), "octopus"),                              # unknown body type
    (dict(PROFILE, pole={"arm": 90}), "arm"),                                        # unknown limb
    (dict(PROFILE, scale={"heda": 0.5}), "heda"),                                    # unknown role in scale
]
for bad, word in BAD_PROFILES:
    try:
        profile(bad)
        raise AssertionError(f"accepted a profile that should fail on {word}")
    except SchemaError as e:
        assert word in str(e), (word, str(e))

# a malformed file is a SchemaError naming the file, never a bare KeyError or TypeError
for bad in (changed(PROFILE, ["bones"], ["torso"]), changed(PROFILE, ["limits"], {"torso": {"max": [1, 1, 1]}}),
            changed(PROFILE, ["scale"], "big"), changed(PROFILE, ["clips"], ["idle"]),
            changed(PROFILE, ["overrides"], ["x"]), changed(PROFILE, ["pole"], "left")):
    try:
        profile(bad)
        raise AssertionError(f"accepted a malformed profile: {bad}")
    except SchemaError as e:
        assert "profile.json" in str(e), str(e)
for bad in (changed(GOOD, ["keys", 0, "frame"], ...), changed(GOOD, ["keys"], 3), changed(GOOD, ["poses"], ["a"]),
            changed(GOOD, ["fps"], "fast"), changed(GOOD, ["limbs"], {"front": [{"frame": 1}]})):
    try:
        gesture(bad)
        raise AssertionError(f"accepted a malformed gesture: {bad}")
    except SchemaError as e:
        assert "g.json" in str(e), str(e)

# one bone cannot play two roles; a profile key the engine does not know is refused, not ignored
for bad, word in ((changed(PROFILE, ["bones", "head"], "torso"), "torso"), (changed(PROFILE, ["scales"], {}), "scales")):
    try:
        profile(bad)
        raise AssertionError(f"accepted a profile that should fail on {word}")
    except SchemaError as e:
        assert word in str(e), (word, str(e))
assert profile(changed(PROFILE, ["about"], "a note")).character == "t"
print("py_schema ok")
