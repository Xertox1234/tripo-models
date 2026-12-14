# Gesture Library Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stage 8 clips come from a library of gesture data applied to any lean rig by one engine, with a transfer step that brings in motion from other skeletons.

**Architecture:** A Python package `scripts/gestures/` run inside headless Blender. Gestures, body types and character profiles are JSON. All rotations in the data are turns about the armature's axes relative to a body type's reference pose; the engine converts to and from bone-local rotations through rest matrices. `apply` writes actions, `extract` reads them back, `transfer` is "read another skeleton's action into roles, then store".

**Tech Stack:** Blender 5.3 (`bpy`, `mathutils`), Python 3.13 for the pure-Python parts, pyright with fake-bpy-module, bash test scripts in `tests/`.

**Spec:** `docs/superpowers/specs/2026-12-12-gesture-library-design.md` (approved 2026-12-12). Read it first.

## Global Constraints

- Blender is `/Applications/Blender.app/Contents/MacOS/Blender`; run scripts with `-b --factory-startup --python-exit-code 1 -P <script> -- <args>` so an assertion fails the command.
- `npx pyright` stays at 0 errors and 0 warnings. Code lives under `scripts/` (pyright's only include). Use `typing.cast` for specific bpy types; `import numpy` takes `# pyright: ignore[reportMissingImports]`.
- Output contract for every applied clip: exact clip name; one action per clip; each on its own muted NLA track of the same name with one strip of the same name starting at frame 1; `idle` the active action; pose reset to rest; scene 24 fps; the armature's bone count unchanged; pose bones in `QUATERNION` mode.
- Blender 5 actions are layered: curves are reached through `action.layers[].strips[].channelbags[].fcurves`.
- Tests must not render and must not need model files: they build their own armatures. Only the round-trip proof (Task 6) reads the characters' `.blend` files, from the main checkout.
- Lean rigs only: no constraints, no non-deform bones except `root`, at most 60 bones.
- Never write inside `characters/orb/` or `characters/shard/` except the new `gestures.json` in each. Never touch `gen/` or `source/`. Leave both `rebuild` scripts and both old clip scripts as they are.
- Skill files (`.claude/skills/**`) are edited with the Edit tool, never the shell. `tests/test_skills.sh` must keep passing.
- No Tripo call that spends credits anywhere in this plan.
- **Commits:** the project rule is "commit only when asked". Each task's commit step runs only if the person has asked for commits in the executing session; otherwise skip it and leave the changes in the working tree. Commits need the sandbox off.

## Review Focus

Each has a test in the task named.

1. A profile maps a role to a bone the rig does not have: `apply` stops before writing anything and names the role and the bone (Task 3).
2. The rig lacks an optional role (no fingers, ears or tail): the gesture is applied without it and the role is listed under `skipped_roles` in the result; a missing required role is an error (Task 3).
3. The rig is not lean (a constraint on a pose bone, or more than 60 bones): `apply` refuses with a message saying which (Task 3).
4. A transfer source at another frame rate or unit scale (30 fps; an armature object scaled 0.01): the stored gesture is at 24 fps and its root movement is in fractions of height, unaffected by the scale (Task 7).
5. Turns of 180 degrees or more and quaternion sign flips (Orb's root turns 180 in `turn_point_up`): keys stay continuous, the bone never takes the long way round, and apply-then-extract returns the same data (Task 4).

---

## File structure

```
scripts/gestures/
  __init__.py
  schema.py      pure Python: load and validate body, gesture and profile JSON
  rigmath.py     bpy: turn <-> bone-local, reference correction, chains, measurements
  build.py       bpy: write actions and NLA tracks to the contract; lean-rig check
  limbs.py       bpy: limb targets with temporary IK, bake, clean-up, twist guard
  extract.py     bpy: action -> gesture data (library function)
  apply.py       CLI
  extract_cli.py CLI
  transfer.py    CLI
  dump.py        CLI: per-frame pose dump to JSON (for the proof)
  compare.py     pure Python: diff two dumps
  preview.py     CLI: frame strips per clip (renders; sandbox off)
  bodies/biped.json, bodies/quadruped.json
  library/biped/*.json, library/quadruped/*.json
tests/
  test_gestures.sh         runs everything below; picked up by run_all.sh
  gestures/rigs.py         test armatures
  gestures/py_schema.py    plain python
  gestures/bl_*.py         run inside Blender
  proof_gestures_roundtrip.sh   not a test_*: needs the main checkout's .blend files
characters/orb/gestures.json, characters/shard/gestures.json
```

Every CLI file starts by putting `scripts/` on `sys.path` (`Path(__file__).resolve().parents[1]`) and reads its arguments after `--`.

## Data formats (shared by all tasks)

Role names carry sides as `.L` / `.R`. `Turn` is `[x, y, z]` degrees, XYZ Euler, armature axes.

**Body** (`bodies/<type>.json`):

```json
{"name": "biped",
 "roles": {"root": {"required": true}, "torso": {"required": true}, "head": {"required": true},
           "shoulder.L": {"required": true}, "fingers.L": {"required": false, "chain": true}},
 "reference": {"shoulder.L": [0.31, 0.0, -0.95]},
 "limbs": {"leg": {"upper": "leg", "lower": "knee"}}}
```

`reference` gives a unit direction in armature space (+Z up, character facing -Y, `.L` on +X) for each role whose rest direction may differ between rigs; roles not listed need no correction. `limbs` names the two-bone chains that limb targets place; each is used per side.

- biped roles: `root`, `torso`, `head`, and per side `shoulder`, `elbow`, `hand`, `fingers` (chain, optional), `thumb` (optional), `leg`, `knee`, `foot`. Limbs: `leg` (`leg`, `knee`). Reference: arms down at the sides, the directions Orb's arm bones have after his `_STAND` pose in `characters/orb/work/make_tutor_v3.py`.
- quadruped roles: `root`, `hips`, `spine`, `chest`, `neck`, `head`, `tail` (chain, optional), and per side `ear` (chain, optional), `upper_arm`, `forearm`, `front_paw`, `thigh`, `shin`, `hock`, `back_paw`. Limbs: `front` (`upper_arm`, `forearm`), `back` (`thigh`, `shin`). Reference: none (Shard's rest pose is the reference; a later quadruped adds directions when it differs).

**Gesture** (`library/<body>/<name>.json`):

```json
{"name": "wave", "body": "quadruped", "kind": "authored", "loop": false, "fps": 24,
 "poses": {"paw_up": {"upper_arm.L": [-80, 0, -48], "tail": {"turn": [12, 0, 0], "taper": 1.0}}},
 "keys": [{"frame": 1, "pose": null, "root": [0, 0, 0]},
          {"frame": 12, "pose": "paw_up", "root": [0, 0, 0]}],
 "limbs": {"front": [{"frame": 1, "weight": 1, "offset": [0, 0, 0]}]}}
```

`pose: null` is the reference pose. `root` is location in fractions of rig height. A chain role's value is `{"turn", "taper"}`: the total turn is split over the chain's bones with weights `(i+1)**(taper-1)`, normalised. A plain `Turn` on a chain role means taper 1. `kind: "sampled"` gestures have no `poses`; each key carries `"turns": {role: Turn}` (per bone for chains: `"turns": {"tail": [Turn, Turn, ...]}`). A limb `offset` is the end of the limb's lower bone, relative to its rest position, in fractions of the limb's length (upper plus lower bone length), written for `.L`; x is mirrored for `.R`.

**Profile** (`characters/<name>/gestures.json`):

```json
{"character": "orb", "body": "biped", "rig": "OrbRig",
 "bones": {"torso": "torso", "fingers.L": ["finger0.L", "finger1.L", "finger2.L", "finger3.L"]},
 "scale": {"all": 1.0, "head": 0.8},
 "limits": {"shoulder.L": {"min": [-180, -120, -90], "max": [180, 120, 90]}},
 "rest_correction": {"hand.L": [0, 0, 80]},
 "pole": {"front": 90, "back": -90},
 "overrides": {"turn_point_up": {"point_up": {"shoulder.R": [0, 100, 0]}}},
 "clips": {"idle": "idle", "wave": "wave", "orb_cheer": "cheer"}}
```

`clips` maps the output clip name to the library gesture; it must contain the seven standard names. `rest_correction` and `pole` are optional overrides of what the engine computes. `scale` multiplies turn angles (as axis-angle about the same axis) and is applied before `limits`; limits clamp each Euler component.

---

### Task 1: Schema and body types

**Files:**
- Create: `scripts/gestures/__init__.py`, `scripts/gestures/schema.py`, `scripts/gestures/bodies/biped.json`, `scripts/gestures/bodies/quadruped.json`
- Test: `tests/gestures/py_schema.py`, `tests/test_gestures.sh`

**Interfaces:**
- Produces (all in `schema.py`, no `bpy` import):
  - `STANDARD_CLIPS: tuple[str, ...]` = the seven names.
  - `class SchemaError(ValueError)`.
  - `load_body(name: str) -> Body`, `load_gesture(body: str, name: str) -> Gesture`, `load_profile(path: Path) -> Profile`, `save_gesture(g: Gesture) -> Path`.
  - Dataclasses `Body(name, roles: dict[str, RoleSpec], reference: dict[str, Vec3], limbs: dict[str, LimbSpec])`, `RoleSpec(required: bool, chain: bool)`, `LimbSpec(upper: str, lower: str)`, `Gesture(name, body, kind, loop, fps, poses, keys, limbs)`, `Key(frame: int, pose: str | None, root: Vec3, turns: dict | None)`, `LimbKey(frame: int, weight: float, offset: Vec3)`, `Profile(character, body, rig, bones, scale, limits, rest_correction, pole, overrides, clips)`.
  - `Body.sided_roles() -> list[str]` expanding per-side roles to `.L` and `.R`.

- [ ] **Step 1: Write `tests/test_gestures.sh`.** It follows `tests/test_check_character.sh`: `cd` to the repo root, run `.venv/bin/python tests/gestures/py_*.py` each, then each `tests/gestures/bl_*.py` through Blender with `--python-exit-code 1`, log to `$TMPDIR/gestures/<name>.log`, print `PASS`/`FAIL` per file, exit non-zero if any failed.

- [ ] **Step 2: Write the failing test `tests/gestures/py_schema.py`**

```python
b = load_body("biped"); q = load_body("quadruped")
assert "shoulder.L" in b.sided_roles() and "fingers.R" in b.sided_roles()
assert b.roles["fingers"].chain and not b.roles["fingers"].required
assert abs(sum(c * c for c in b.reference["shoulder.L"]) - 1) < 1e-6
assert q.limbs["front"] == LimbSpec("upper_arm", "forearm") and q.reference == {}
# rejects: unknown role in a pose, a pose name a key refers to that does not exist, frames not
# increasing, a profile whose clips lack a standard name, a profile bone list on a non-chain role
for bad, word in ((GESTURE_UNKNOWN_ROLE, "elbow.X"), (GESTURE_MISSING_POSE, "paw_up"),
                  (GESTURE_FRAMES, "frame"), (PROFILE_NO_NOD, "nod"), (PROFILE_LIST_ON_PLAIN, "torso")):
    try: validate(bad); raise AssertionError("accepted")
    except SchemaError as e: assert word in str(e), e
```

`validate` here stands for the matching `load_*` on a temp file; the five bad documents are literals in the test.

- [ ] **Step 3: Run `bash tests/test_gestures.sh`.** Expected: FAIL (no module `gestures.schema`).
- [ ] **Step 4: Implement `schema.py` and the two body files** with the roles, limbs and reference listed under Data formats. Biped reference directions: compute once from `_STAND` (shoulder `(0,∓44,0)`, elbow `(-10,±12,0)`) applied to Orb's rest directions read from `~/projects/tripo-models/characters/orb/work/orb_work_v3.blend`, and write the numbers into `biped.json`.
- [ ] **Step 5: Run `bash tests/test_gestures.sh` and `npx pyright`.** Expected: PASS; 0 errors, 0 warnings.
- [ ] **Step 6: Commit** (see Global Constraints): `gestures: schema and body types`.

### Task 2: Rig math

**Files:**
- Create: `scripts/gestures/rigmath.py`, `tests/gestures/rigs.py`
- Test: `tests/gestures/bl_rigmath.py`

**Interfaces:**
- Consumes: `Body`, `Profile` from Task 1.
- Produces in `rigmath.py`:
  - `turn_to_local(bone: bpy.types.Bone, turn: Matrix) -> Quaternion`: `(rest⁻¹ · turn · rest)` with `rest = bone.matrix_local.to_3x3()`.
  - `local_to_turn(bone: bpy.types.Bone, q: Quaternion) -> Matrix`: the inverse.
  - `turn_matrix(t: Turn) -> Matrix` and `matrix_turn(m: Matrix, near: Turn | None = None) -> Turn` (XYZ Euler degrees; `near` picks the Euler solution closest to the previous key).
  - `resolve_bones(rig, body, profile) -> RoleMap` where `RoleMap.bones: dict[str, list[str]]`, `RoleMap.skipped: list[str]`; raises `SchemaError` for a mapped bone the rig lacks or a missing required role.
  - `rest_corrections(rig, body, profile, roles: RoleMap) -> dict[str, Matrix]`.
  - `spread(turn: Turn, taper: float, n: int) -> list[Turn]`.
  - `rig_height(rig) -> float`: max minus min z over all bone heads and tails in rest, armature space.
  - `limb_length(rig, roles: RoleMap, limb: LimbSpec, side: str) -> float`.
- Produces in `tests/gestures/rigs.py`: `make_biped(name="Rig", rename: dict[str, str] | None = None, roll_deg: float = 0.0, arms: str = "down", height: float = 1.0) -> bpy.types.Object` (`arms` is `"down"`, `"tpose"` or `"apose"`; bones named as the biped roles unless renamed; fingers are three bones per hand) and `make_quadruped(tail_bones: int = 6) -> bpy.types.Object` (Shard's bone names and proportions from `characters/shard/work/make_rig.py`).

Rest correction: walk roles parent-first. For a role in `body.reference`, take the bone's rest direction (head to tail, armature space), rotate it by the parent role's accumulated correction, and the correction is the shortest-arc rotation from that to the reference direction. A `profile.rest_correction` entry replaces the computed value. The matrix applied under a key for a role is `turn · correction`.

- [ ] **Step 1: Write the failing test `tests/gestures/bl_rigmath.py`**

```python
down, tpose = make_biped("A"), make_biped("B", arms="tpose", roll_deg=37)
body, prof = load_body("biped"), identity_profile(down)
# round trip on a rolled bone
t = turn_matrix((20, -35, 60)); b = tpose.data.bones["elbow.L"]
assert close(local_to_turn(b, turn_to_local(b, t)), t, 1e-5)
# arms-down rig needs no correction; T-pose shoulders need about 90 degrees
assert angle(rest_corrections(down, body, prof, resolve_bones(down, body, prof))["shoulder.L"]) < 1.0
c = rest_corrections(tpose, body, identity_profile(tpose), resolve_bones(tpose, body, identity_profile(tpose)))
assert 60 < angle(c["shoulder.L"]) < 100
# corrected T-pose arm points where the reference says
assert direction_after(tpose, "shoulder.L", c["shoulder.L"]).angle(Vector(body.reference["shoulder.L"])) < radians(0.5)
assert spread((12, 0, 6), 1.0, 6) == [(2, 0, 1)] * 6
w = spread((10, 0, 0), 1.6, 6); assert abs(sum(x[0] for x in w) - 10) < 1e-6 and w[5][0] > w[0][0]
assert abs(rig_height(make_biped("C", height=2.0)) - 2 * rig_height(down)) < 1e-5
assert near(matrix_turn(turn_matrix((0, 0, 180)), near=(0, 0, 170)), (0, 0, 180))
```

- [ ] **Step 2: Run `bash tests/test_gestures.sh`.** Expected: `bl_rigmath` FAIL.
- [ ] **Step 3: Implement `rigs.py` and `rigmath.py`.**
- [ ] **Step 4: Run the tests and `npx pyright`.** Expected: PASS; clean.
- [ ] **Step 5: Commit**: `gestures: rig math and test rigs`.

### Task 3: Apply engine

**Files:**
- Create: `scripts/gestures/build.py`, `scripts/gestures/apply.py`, `scripts/gestures/library/biped/_test_nod.json`
- Test: `tests/gestures/bl_apply.py`

**Interfaces:**
- Consumes: Task 1 loaders; Task 2 `resolve_bones`, `rest_corrections`, `turn_to_local`, `spread`, `rig_height`.
- Produces in `build.py`:
  - `check_lean(rig) -> None` raising `SchemaError` ("not a lean rig: constraint on <bone>" / "not a lean rig: 73 bones (limit 60)").
  - `apply_profile(rig, profile: Profile, only: list[str] | None = None) -> ApplyResult` with `ApplyResult(clips: list[str], skipped_roles: list[str], bone_count: int)`. It validates everything (lean, bones, gestures exist) before creating any action.
  - `write_action(rig, clip: str, gesture: Gesture, ctx: RigContext) -> bpy.types.Action` (used by Task 5 and 7); `RigContext(roles, corrections, height, profile, body)`.
- `apply.py` CLI: `-- --profile FILE --out BLEND [--only a,b]`; prints `[gestures] <clip>: frames 1-N` per clip and the `skipped_roles` line; saves the file.

Keying matches the existing scripts so the proof can pass: for each key and every mapped bone, set `rotation_quaternion`, flip its sign when the dot product with the previous key's is negative, `keyframe_insert` with default interpolation; root location keyed on every key. Replacing an existing action or track of the same name, as `make_clips.py` lines 171 to 175 do.

- [ ] **Step 1: Write the failing test `tests/gestures/bl_apply.py`**

```python
rig = make_biped("Rig"); prof = profile_for(rig, clips={c: "_test_nod" for c in STANDARD_CLIPS})
res = apply_profile(rig, prof); ad = rig.animation_data
assert sorted(a.name for a in bpy.data.actions) == sorted(STANDARD_CLIPS)
assert all(t.mute and t.name in STANDARD_CLIPS and t.strips[0].name == t.name for t in ad.nla_tracks)
assert ad.action.name == "idle" and bpy.context.scene.render.fps == 24
assert res.bone_count == len(rig.data.bones) and all(pb.rotation_quaternion == Quaternion() for pb in rig.pose.bones)
apply_profile(rig, prof)                                   # idempotent
assert len(bpy.data.actions) == 7 and len(ad.nla_tracks) == 7
head_down = pose_at(rig, "nod", 9, "head")                 # _test_nod: head [14,0,0] at frame 9
assert abs(pitch_deg(head_down) - 14) < 0.1
# Review Focus 2, 1, 3
nofingers = make_biped("NF", fingers=False)
assert "fingers.L" in apply_profile(nofingers, profile_for(nofingers, clips=...)).skipped_roles
for mutate, word in ((map_role("torso", "nope"), "nope"), (drop_role("head"), "head"),
                     (add_constraint("elbow.L"), "constraint on elbow.L"), (add_bones(40), "limit 60")):
    r, p = mutate(); n = len(bpy.data.actions)
    try: apply_profile(r, p); raise AssertionError("accepted")
    except SchemaError as e: assert word in str(e)
    assert len(bpy.data.actions) == n                      # nothing written
# amplitude scale and limits
assert abs(pitch_deg(pose_at(*applied(scale={"head": 0.5}), "nod", 9, "head")) - 7) < 0.1
assert abs(pitch_deg(pose_at(*applied(limits={"head": {"min": [-5, 0, 0], "max": [5, 0, 0]}}), "nod", 9, "head")) - 5) < 0.1
```

`make_biped` gains a `fingers: bool = True` parameter here.

- [ ] **Step 2: Run.** Expected: `bl_apply` FAIL.
- [ ] **Step 3: Implement `build.py` and `apply.py`.**
- [ ] **Step 4: Run tests and pyright.** Expected: PASS; clean.
- [ ] **Step 5: Commit**: `gestures: apply engine`.

### Task 4: Extract and round trip

**Files:**
- Create: `scripts/gestures/extract.py`, `scripts/gestures/extract_cli.py`, `scripts/gestures/dump.py`, `scripts/gestures/compare.py`
- Test: `tests/gestures/bl_extract.py`

**Interfaces:**
- Consumes: Task 2 `local_to_turn`, `matrix_turn`, corrections; Task 3 `apply_profile`.
- Produces:
  - `extract_action(rig, action: bpy.types.Action, name: str, ctx: RigContext, tolerance_deg: float = 0.25) -> Gesture` (`kind="sampled"`): samples every frame of the action's range, removes the rest correction, converts to role turns and root fractions, then drops keys that the neighbours' interpolation reproduces within the tolerance.
  - `extract_cli.py`: `-- --profile FILE --action NAME --as GESTURE` writes `library/<body>/<GESTURE>.json`.
  - `dump.py`: `-- --out FILE [--rig NAME]` writes `{clip: {frame: {bone: [w, x, y, z] armature-space rotation, "root": [x, y, z]}}}` for every action on the rig's NLA tracks, every frame.
  - `compare.py A B --deg 1 --mm 1 [--clips a,b]`: prints the worst angle and root distance per clip, exits 1 if any exceeds the limit or a clip, frame or bone is missing from B.

- [ ] **Step 1: Write the failing test `tests/gestures/bl_extract.py`**

```python
rig = make_biped("Rig", roll_deg=25, arms="apose"); prof = profile_for(rig, clips=seven("_test_nod"))
apply_profile(rig, prof); before = dump(rig)
g = extract_action(rig, bpy.data.actions["nod"], "nod_again", ctx_for(rig, prof))
assert g.kind == "sampled" and len(g.keys) < 34            # reduced, not one key per frame
save_gesture(g); prof.clips["nod"] = "nod_again"; apply_profile(rig, prof)
assert worst_angle(before["nod"], dump(rig)["nod"]) < 0.5
# Review Focus 5: a half turn of the root and a flip-prone arm
rig2 = make_biped("Spin"); apply_gesture(rig2, SPIN)       # root [0,0,0] -> [0,0,180] -> [0,0,0]; shoulder.R to [0,170,0]
d = dump(rig2)["spin"]
assert max_step_deg(d, "root") < 20 and max_step_deg(d, "shoulder.R") < 20   # per frame: never the long way
g2 = extract_action(rig2, bpy.data.actions["spin"], "spin2", ctx_for(rig2))
assert worst_angle(d, dump_after_apply(rig2, g2)) < 0.5
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement the four files.** `dump` evaluates with `scene.frame_set` and reads `pose.bones[b].matrix` (armature space) relative to the bone's rest.
- [ ] **Step 4: Run tests and pyright.** Expected: PASS; clean.
- [ ] **Step 5: Commit**: `gestures: extract, dump and compare`.

### Task 5: Limb targets

**Files:**
- Create: `scripts/gestures/limbs.py`
- Modify: `scripts/gestures/build.py` (`write_action` calls `place_limbs` when the gesture has `limbs`)
- Test: `tests/gestures/bl_limbs.py`

**Interfaces:**
- Consumes: `RigContext`, `limb_length`, `LimbSpec`.
- Produces: `place_limbs(rig, action, gesture: Gesture, ctx: RigContext) -> None` and `twist_guard(rig, action, ctx: RigContext, limit_deg: float = 30.0) -> float` (returns the worst twist; raises `SchemaError` above the limit, naming the bone).

This is `make_clips.py` lines 196 to 274 made general: per limb and side add a target bone at the lower bone's tail and a pole bone; add an IK constraint (chain 2) on the lower bone; key the constraint's influence and the target's location (offset × limb length, x mirrored for `.R`); bake with `bpy.ops.nla.bake(visual_keying=True, use_current_action=True, bake_types={"POSE"})`; remove constraints, helper bones and every curve that names them. Pole position: the lower bone's head moved 0.3 × limb length along the horizontal direction the joint already points in rest (the component of `lower.head − midpoint(upper.head, lower.tail)` perpendicular to the upper-head-to-lower-tail line). Pole angle: `profile.pole[limb]` when given, else the angle that leaves the rest pose unchanged at weight 1 (try −90, 0, 90, 180 and keep the one with the smallest rest-pose change).

- [ ] **Step 1: Write the failing test `tests/gestures/bl_limbs.py`**

```python
rig = make_quadruped(); n = len(rig.data.bones)
apply_gesture(rig, HOP)       # root drops 0.05 of height at frame 8, limbs front+back weight 1, offset [0,0,0]
for f in (1, 8):
    for b in ("forearm.L", "forearm.R", "shin.L", "shin.R"):
        assert (tail_world(rig, b, f) - tail_world(rig, b, 1)).length < 0.002       # paws stay planted
assert len(rig.data.bones) == n and not any(pb.constraints for pb in rig.pose.bones)
assert not any("constraints[" in fc.data_path or "ik_" in fc.data_path for fc in all_fcurves())
apply_gesture(rig, REACH)     # front limb offset [0, -0.3, 0.1] at frame 10, weight 1
L = limb_length_of(rig, "front", "L")
assert (tail_world(rig, "forearm.L", 10) - tail_world(rig, "forearm.L", 1) - Vector((0, -0.3 * L, 0.1 * L))).length < 0.003
assert tail_world(rig, "forearm.R", 10).x == approx(-tail_world(rig, "forearm.L", 10).x, 1e-3)
assert twist_guard(rig, bpy.data.actions["reach"], ctx) < 30
try: twist_guard(rig, twisted_action(rig, "upper_arm.L", 120), ctx); raise AssertionError
except SchemaError as e: assert "upper_arm.L" in str(e)
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run tests and pyright.** Expected: PASS; clean.
- [ ] **Step 5: Commit**: `gestures: limb targets`.

### Task 6: Library content and the round-trip proof

**Files:**
- Create: `scripts/gestures/library/quadruped/{idle,wave,think,point,nod,happy_hop,turn_point_up,tail_swirl,curl_rest,sit_listen,ear_flick}.json`, `scripts/gestures/library/biped/{idle,wave,think,point,nod,happy_hop,turn_point_up,cheer,clap,curious,dance,hop,no,oops,shrug,spin}.json`, `characters/shard/gestures.json`, `characters/orb/gestures.json`, `tests/proof_gestures_roundtrip.sh`
- Delete: `scripts/gestures/library/biped/_test_nod.json` moves to `tests/gestures/` (tests pass a library directory override: add `library_dir: Path | None = None` to `load_gesture`).
- Test: `tests/gestures/py_library.py`

**Interfaces:**
- Consumes: everything above.
- Produces: the library and the two profiles. Shard's profile: `scale.all` 1.0, `pole` `{"front": 90, "back": -90}`, `clips` mapping all eleven names to themselves. Orb's profile: `rest_correction` for every arm role from `_STAND`; `overrides` none (his `turn_point_up` poses are the biped library's poses as they stand); `clips` mapping the seven standard names to themselves and `orb_cheer` … `orb_spin` to the nine plain names.

Sources and method:
- Shard's eleven clips are **authored**. Write a throwaway converter (not kept in the repo) that imports the pose dictionaries from `characters/shard/work/make_clips.py`, converts each bone-local Euler turn to an armature-axis turn through the rest matrices in `~/projects/tripo-models/characters/shard/work/shard_rig.blend`, folds the six tail bones into one `tail` chain value (turn = sum, taper as in the source's `tail()` call), divides root locations by `rig_height`, and divides `SIT_T`/`LIE_T` by the limb length. `ear_01`/`ear_02` map to the `ear` chain as explicit per-bone turns.
- Orb's `happy_hop` and `turn_point_up` are **authored**: the poses in `make_tutor_v3.py`, each turn re-expressed relative to the standing reference (`turn_new = turn_old · correction⁻¹` for arm roles a pose sets; arm roles a pose does not set become absent).
- Orb's other fourteen clips are **sampled**: `extract_cli.py` on `~/projects/tripo-models/characters/orb/work/orb_work_v3.blend`.

- [ ] **Step 1: Write `tests/gestures/py_library.py`**

```python
for body, names in (("quadruped", SHARD_11), ("biped", ORB_16)):
    for n in names: assert load_gesture(body, n).body == body
for p in ("characters/shard/gestures.json", "characters/orb/gestures.json"):
    prof = load_profile(Path(p)); assert set(STANDARD_CLIPS) <= set(prof.clips)
    for g in prof.clips.values(): load_gesture(prof.body, g)
assert load_gesture("quadruped", "idle").loop and load_gesture("biped", "idle").loop
assert load_gesture("quadruped", "happy_hop").limbs.keys() == {"front", "back"}
assert {k for k in load_profile(Path("characters/orb/gestures.json")).clips if k.startswith("orb_")} == ORB_EXTRAS_9
```

- [ ] **Step 2: Write `tests/proof_gestures_roundtrip.sh`.** Arguments: `MODELS=${MODELS:-$HOME/projects/tripo-models}`, `OUT=${OUT:-/Volumes/U34Bolt/tripo-models/tmp/gestures_proof}` (check the drive is mounted with the `df` test in the user's global instructions; if it is not, or `/Volumes/U34Bolt/tripo-models/` does not exist, stop and ask the person: that folder needs their `sudo`). For each character: `dump.py` on the approved file (`shard_clips.blend`; `orb_work_v3.blend`) to `ref.json`; `apply.py` on the rig file (`shard_rig.blend`; `orb_work_v3.blend`) with the profile, `--out $OUT/<name>_applied.blend`; `dump.py` on that; `compare.py ref.json new.json --deg 1 --mm 1`. Exit non-zero if either character fails.
- [ ] **Step 3: Run both.** Expected: `py_library` FAIL (no files); the proof fails at `apply`.
- [ ] **Step 4: Produce the library and the profiles** as described under Sources and method.
- [ ] **Step 5: Run `bash tests/test_gestures.sh` and `bash tests/proof_gestures_roundtrip.sh`.** Expected: PASS, and the proof prints for every clip a worst angle under 1 degree and a worst root distance under 1 mm. If `sit_listen` or `curl_rest` misses only because the computed pole position differs from Shard's hand-placed one, add an optional `pole_offset` to the profile's `pole` entry rather than loosening the limit, and note it in the spec's limb-target paragraph.
- [ ] **Step 6: Confirm nothing else changed:** `git status --short characters/` shows only the two `gestures.json` files.
- [ ] **Step 7: Commit**: `gestures: library content from Orb and Shard, round-trip proof`.

### Task 7: Transfer

**Files:**
- Create: `scripts/gestures/transfer.py`
- Test: `tests/gestures/bl_transfer.py`

**Interfaces:**
- Consumes: `extract_action`, `rest_corrections`, `resolve_bones`, `save_gesture`.
- Produces:
  - `transfer_action(src_rig, action, body: Body, bone_map: dict[str, str | list[str]], name: str, loop: bool = False, trim: tuple[int, int] | None = None) -> Gesture`.
  - CLI: `-- --source FILE(.fbx|.glb|.bvh|.blend) --map MAP.json --body biped --as NAME [--action NAME] [--loop] [--trim A:B]`. Imports the file, picks the armature (the only one, or `--rig`), stores the gesture, prints its key count and length.

A transfer is an extract on the source rig, with a profile made from the bone map and the corrections computed from the source's own rest pose. Three additions: resample to 24 fps by evaluating at `frame × src_fps / 24`; measure height and root movement in world space so object scale cancels; for `--loop`, blend the last 6 frames toward the first key so the first and last keys are equal. Source bones the map does not name are ignored.

- [ ] **Step 1: Write the failing test `tests/gestures/bl_transfer.py`**

```python
src = make_biped("Src"); apply_gesture(src, load_gesture("biped", "wave"))
names = {r: "mixamorig:" + r.replace(".", "_") for r in src_bone_names(src)}
other = make_biped("Other", rename=names, roll_deg=40, arms="tpose", height=1.7)
copy_motion_naively(src, other, "wave_src")                 # test helper: bakes src's world rotations onto other
g = transfer_action(other, bpy.data.actions["wave_src"], load_body("biped"), invert(names), "wave_back")
dst = make_biped("Dst", arms="apose", height=0.6); apply_gesture(dst, g)
for f in (1, 12, 24, 36, 49):
    for hand in ("hand.L", "hand.R"):
        a = tail_world(src, hand, f, clip="wave") / rig_height(src)
        b = tail_world(dst, hand, f, clip="wave_back") / rig_height(dst)
        assert (a - b).length < 0.02                         # hands reach the same place, relative to height
# Review Focus 4: 30 fps source on an armature scaled 0.01
fast = make_biped("Fast", height=100); fast.scale = (0.01,) * 3; scene.render.fps = 30
apply_gesture(fast, HOP_30)                                  # 30 frames, root rises 10 units at frame 15
g30 = transfer_action(fast, bpy.data.actions["hop"], load_body("biped"), identity_map(fast), "hop24")
assert g30.fps == 24 and g30.keys[-1].frame == 24
assert abs(max(k.root[2] for k in g30.keys) - 0.1) < 0.005   # 10 of 100 units = 0.1 of height
loop = transfer_action(other, bpy.data.actions["wave_src"], load_body("biped"), invert(names), "w", loop=True)
assert loop.loop and loop.keys[0].turns == loop.keys[-1].turns
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `transfer.py`.**
- [ ] **Step 4: Run tests and pyright.** Expected: PASS; clean.
- [ ] **Step 5: Commit**: `gestures: transfer from another skeleton`.

### Task 8: Preview, stage 8 and docs

**Files:**
- Create: `scripts/gestures/preview.py`
- Modify: `.claude/skills/animate-clips/SKILL.md` (Edit tool), `.claude/skills/rig-character/SKILL.md:25` (Edit tool), `CLAUDE.md` (Scripts section), `tests/test_skills.sh` only if a check there names text that changed
- Test: `tests/test_skills.sh`, `tests/run_all.sh`

**Interfaces:**
- Consumes: `apply.py`, `extract_cli.py`, `transfer.py` CLIs.
- Produces: `preview.py` CLI: `Blender -b <clips.blend> -P scripts/gestures/preview.py -- <out dir> [--rig NAME] [clip ...]`, `characters/shard/work/preview_clips.py` with the rig name taken from the argument or the only armature, and the camera framed from the rig's bounds. Six frames per clip, a front row and a three-quarter row, clip name and frame number stamped.

- [ ] **Step 1: Write `preview.py`** from `characters/shard/work/preview_clips.py`. Check it with the sandbox off on the proof output: `Blender -b $OUT/shard_applied.blend -P scripts/gestures/preview.py -- $OUT/preview wave sit_listen`. Expected: two PNGs; read both and confirm the poses match `~/projects/tripo-models/characters/shard/work/clips/wave.png`.
- [ ] **Step 2: Edit `animate-clips/SKILL.md` section 2 ("Make each clip").** Replace its two bullets ("A source animation exists … Auto-Rig Pro Remap" and "No source … make_tutor_v3.py is the worked example") with:
  - write `characters/<name>/gestures.json` (body type, bone map, the seven standard clips plus the brief's extras), then run `apply.py` to `work/<name>_clips.blend`;
  - tune through the profile (`scale`, `limits`, `overrides`), re-apply, never by editing the actions;
  - a gesture the library lacks: write it as a new library file for the body type (authored), or bring a source animation in with `transfer.py`; Tripo motions need a Tripo-rigged copy of the model and spend credits, so ask first;
  - a body type the library lacks (floating, six legs): add `bodies/<type>.json` first.
  Keep the section's remaining bullets (naming, loops, visibility from the front). Section 3 points at `preview.py`. Keep the Entry check, approval stop and Exit unchanged.
- [ ] **Step 3: Edit `rig-character/SKILL.md` line 25:** append "A character whose clips come from the gesture library needs a lean rig (deform bones only, under 60, no controllers), as in `characters/shard/work/make_rig.py`; the library does not drive Auto-Rig Pro's control rig."
- [ ] **Step 4: Add to `CLAUDE.md` under Scripts** one bullet: what `scripts/gestures/` is, the three commands (`apply.py`, `extract_cli.py`, `transfer.py`), where the library and profiles live, and that `tests/proof_gestures_roundtrip.sh` needs the main checkout's model files.
- [ ] **Step 5: Run `bash tests/test_skills.sh`, `bash tests/test_gestures.sh`, `npx pyright`.** Expected: all pass. Then `bash tests/run_all.sh`; tests that fail only because this worktree has no model files (`test_check_character`, `test_viewer`, `test_optimize`) are reported as such, not fixed here.
- [ ] **Step 6: Commit**: `gestures: preview, stage 8 uses the library`.

---

## After the plan (not tasks)

- **Tripo spike** (spec, proof 4): one Tripo-rigged biped, one preset motion, exported and run through `transfer.py` onto Orb. It spends credits, so it starts only when the person says yes to the spend. It answers the open questions listed in the spec.
- **Phase 2** (Blender panel) and **phase 3** (texture bench) each get their own design.
