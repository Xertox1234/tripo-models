"""The shipped library: Shard's and Orb's gestures load, and their profiles name gestures that exist."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from gestures.schema import LIBRARY_DIR, STANDARD_CLIPS, load_gesture, load_profile  # noqa: E402

SHARD_11 = [*STANDARD_CLIPS, "tail_swirl", "curl_rest", "sit_listen", "ear_flick"]
ORB_EXTRAS_9 = ["cheer", "clap", "curious", "dance", "hop", "no", "oops", "shrug", "spin"]
ORB_16 = [*STANDARD_CLIPS, *ORB_EXTRAS_9]

for body, names in (("quadruped", SHARD_11), ("biped", ORB_16)):
    for n in names:
        g = load_gesture(body, n)
        assert g.body == body and g.name == n and g.keys[0].frame == 1, (body, n)
    assert sorted(p.stem for p in (LIBRARY_DIR / body).glob("*.json")) == sorted(names), body   # and nothing else
assert load_gesture("quadruped", "idle").loop and load_gesture("biped", "idle").loop
assert not load_gesture("quadruped", "wave").loop
# Shard's are written by hand as named poses; the three that plant her paws say so
for n in SHARD_11:
    g = load_gesture("quadruped", n)
    assert g.kind == "authored" and g.poses, n
    assert (set(g.limbs) == {"front", "back"}) == (n in ("happy_hop", "sit_listen", "curl_rest")), n
# a tail value is a total spread along the chain with a taper; the widest sweeps are kept bone by bone,
# because Shard's source spread them about her tail bones' own (slightly tilted) axes
tail = load_gesture("quadruped", "think").poses["think"]["tail"]
assert tail.turn is not None and abs(tail.taper - 1.6) < 1e-3 and tail.per_bone is None, tail
wide = load_gesture("quadruped", "tail_swirl").poses["swirl_l"]["tail"]
assert wide.per_bone is not None and len(wide.per_bone) == 6, wide
# Orb's two scripted clips are authored, the fourteen recorded from his rig are sampled
for n in ORB_16:
    assert load_gesture("biped", n).kind == ("authored" if n in ("happy_hop", "turn_point_up") else "sampled"), n
assert load_gesture("biped", "turn_point_up").poses["point_up"]["root"].turn == (0, 0, 180)
# the library's point-up is the plain one, arm raised high; Orb's level upper arm (his helmet hides a raised
# one) is an override in his own profile
from gestures.schema import load_profile  # noqa: E402
up = load_gesture("biped", "turn_point_up").poses
assert all(145 <= 44 + up[p]["shoulder.R"].turn[1] <= 160 for p in ("point_up", "point_up_b")), up["point_up"]["shoulder.R"]
orb = load_profile(Path(__file__).resolve().parents[2] / "characters" / "orb" / "gestures.json").overrides["turn_point_up"]
assert orb["point_up"]["shoulder.R"].turn == (0, 56, 0) and orb["point_up_b"]["shoulder.R"].turn == (0, 56, 0)
assert orb["point_up"]["elbow.R"].turn == (-7.6652, 71.6423, -16.9881)

shard = load_profile(REPO / "characters/shard/gestures.json")
orb = load_profile(REPO / "characters/orb/gestures.json")
for prof in (shard, orb):
    for clip, gesture in prof.clips.items():
        load_gesture(prof.body, gesture)
assert shard.body == "quadruped" and shard.rig == "ShardRig" and list(shard.clips) == SHARD_11
assert shard.pole["front"].angle == 90 and shard.pole["back"].angle == -90
assert orb.body == "biped" and orb.rig == "OrbRig"
assert {c: g for c, g in orb.clips.items() if c.startswith("orb_")} == {f"orb_{n}": n for n in ORB_EXTRAS_9}
assert orb.rest_correction["hand.L"] == (0, 0, 80) and orb.rest_correction["shoulder.R"] == (0, 44, 0)
assert orb.bones["fingers.L"] == ["finger0.L", "finger1.L", "finger2.L", "finger3.L"]
print("py_library ok")

# the biped reference pose is about the arms: legs stay as each character's rig has them
from gestures.schema import load_body  # noqa: E402
assert not [r for r in load_body("biped").reference if r.startswith(("leg", "knee"))]
