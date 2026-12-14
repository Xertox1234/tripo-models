# Gesture library: design

Date: 2026-12-12. Status: approved 2026-12-12.

## Intent

Stage 8 (clips) writes every character's gestures from scratch. Orb's are in
`characters/orb/work/make_tutor_v3.py` (and an older build script outside this repo); Shard's are in
`characters/shard/work/make_clips.py`. Each is a one-off script tied to one rig's bone names and axes.
A third character would mean a third script.

The gesture library replaces that with our own animation tool: gestures stored once as data, an
engine that applies them to a rig, and a transfer step that brings in motion made elsewhere (Tripo's
motion presets and text-to-motion, motion-capture files) and fits it onto our lean rigs.

Why: the person wants the workshop to own its tools instead of buying add-ons, and named animation
as one of the three areas that matter most for character generation (with textures and AI tools).
Clips are the most repeated hand work in the flow.

This is phase 1 of three. Phase 2 is a thin Blender panel over the same engine; phase 3 is the
texture bench. Neither is designed here.

## Goals

- A new character of a known body type gets all seven standard clips from the library with no
  gesture written by hand, then per-character tuning on top.
- Gestures written once are reused: a gesture is data, not a script.
- Motion from another skeleton (Tripo's rig, a mocap file) can be fitted onto one of our rigs, cleaned
  up and stored as a library gesture.
- The output meets the existing contract unchanged: exact clip names, one action per clip, each on
  its own muted NLA track of the same name, `idle` active, pose reset to rest, 24 fps, no bones added
  (under 60), and `check_character.py` reports `standard_clips_missing: []`.
- Everything is testable headless, with no GPU, in `tests/run_all.sh`.

## Non-goals

- A Blender panel or any UI (phase 2).
- Textures (phase 3).
- Faces and expressions. The tutor draws the face at runtime.
- Replacing a full retargeting product. The transfer step handles one armature to one armature
  through a bone map, for bodies we have a body type for.
- Changing Orb's or Shard's finished files. Both are `Stage: complete`.

## Anti-goals (failure even if it works)

- "One gesture fits every body." A paw wave is not a hand wave. Forcing one data set across body
  types gives motion that technically plays and looks wrong.
- Losing character. Shard is calm and small in her movements; Orb is bouncy. A library that makes
  them move alike has failed.
- Spending Tripo credits without asking, or needing credits to run the tests.
- A second clip pipeline for new characters. From phase 1 on, stage 8 has one way of making clips:
  the library. (Orb and Shard keep their old scripts; see "Orb and Shard" below.)

## Constraints

- Blender 5.3, Python scripts type-checked by `npx pyright` at 0 errors and 0 warnings. Pyright
  only includes `scripts/`, so the code lives there.
- Blender 5 actions are layered: curves are in layer > strip > channelbag per slot (see the helper
  removal in Shard's script).
- glTF export uses `export_animation_mode="ACTIONS"` and writes every action on an NLA track.
- Renders need the sandbox off; tests must not render.
- `.blend` and `.glb` files are git-ignored. This worktree has none of the characters' model files;
  they are in the main checkout (`~/projects/tripo-models/characters/...`). Tests cannot depend on them.
- Skill files are edited with the Edit or Write tool, never the shell. `tests/test_skills.sh` must
  keep passing.
- Tripo motion tools work only on a model rigged by Tripo and spend credits. Ask before any spend.
- Never edit `gen/` or `source/`. Commit only when asked.

## What exists today

Two keying styles:

- **Orb** (biped, 25 bones: `root`, `torso`, `head`, `shoulder/elbow/hand`, four fingers and a thumb
  per hand, `leg/knee/foot`): a pose is turns in degrees about the armature's own X, Y, Z axes,
  converted to each bone through its rest matrix (`bone_turn`). A default "standing" arm pose is
  merged into every pose. Root lift is a single height in metres.
- **Shard** (quadruped, 30 bones: `root`, `hips`, `spine`, `chest`, `neck`, `head`, two ear bones per
  side, `upper_arm/forearm/front_paw`, `thigh/shin/hock/back_paw`, six tail bones): a pose is turns
  about each bone's own local axes, relying on roll 0. Root location in metres. Three clips plant the
  paws with temporary IK bones that are baked and removed, followed by a guard that fails if a leg
  bone spins about its own axis.

Orb's style does not depend on how a bone is oriented, so it survives a change of skeleton.
Shard's does not.

## Approaches

- **A. Own gestures only.** A library of scripted gestures per body type. Free, works for every body,
  but every new gesture is written by hand.
- **B. Own gestures plus a transfer step.** The same library, plus a tool that fits motion from
  another skeleton onto ours. Hand-written gestures cover unusual bodies; Tripo and mocap cover
  bipeds.
- **C. AI first.** Take everything from Tripo. Fast for bipeds, no use for a fox, a running credit
  cost, and nothing we own.

**Picked: B** (the person, 2026-12-12). They also chose "both" for who operates the tools: the engine
first, driven by Claude through the flow, then a Blender panel (phase 2).

## Design

### Pose representation (Claude's call)

One representation for everything in the library: for each role, a turn in degrees (X, Y, Z, applied
as an XYZ Euler) about the **armature's axes, relative to the body type's reference pose**. The
engine converts to each bone's local rotation through its rest matrix, so bone roll and axis
conventions stop mattering. Root movement is stored as a fraction of the character's height, not
metres.

**Reference pose (Claude's call).** Each body type stores a reference pose as one direction per role
in armature space. Biped: standing, arms down at the sides (Orb's `_STAND` arms, not his rest pose,
which has the arms out). Quadruped: Shard's rest pose. When a rig's rest pose differs from the
reference, `apply` works out the correction per role from the two directions and applies it under
every key, so a new biped modelled in a T-pose or an A-pose gets the same gestures. Orb's "merge the
standing arms unless the pose sets the shoulder" rule therefore disappears from the format: his
existing poses are converted once into turns relative to the standing reference. A direction fixes a
bone's aim but not its twist, so a profile may give the correction for a role outright (Orb's hands
turn 80 degrees about their own length between rest and standing). `extract` removes
the same correction, so applying and extracting are exact opposites.

### Body types and roles

A gesture belongs to a **body type**. Each body type defines a fixed list of **roles** (generic bone
names) and a reference rest pose that its gestures assume.

- `biped`: root, torso, head, shoulder, elbow, hand, fingers, leg, knee, foot (taken from Orb).
- `quadruped`: root, hips, spine, chest, neck, head, ears, front leg (three roles), back leg (four
  roles), tail chain (taken from Shard).
- More are added when a character needs one. A floating body is a later body type, not built now.

A chain role (tail, spine, fingers) can map to any number of bones; the engine spreads the turn along
the chain with a taper, as Shard's `tail()` does.

### Gesture files

One file per gesture per body type, as data (format is the builder's choice; JSON or a Python
literal). It holds: name, body type, whether it loops, named poses (role to turn), the key list
(frame, pose, root offset), and optional limb targets. No code in a gesture file.

**Limb targets (Claude's call).** A key list per limb: frame, how strongly the limb is placed (0 to
1), and where its end goes, as an offset from its rest position in fractions of that limb's length,
written for the left side and mirrored. An empty offset means "stay planted" (`happy_hop`); Shard's
sit and lie-down targets (`SIT_T`, `LIE_T`) become offsets of this kind. The engine sets up the
temporary IK itself: it places the pole on the side the joint already bends in the rest pose. A
profile may override the pole angle per limb, because Shard's front legs needed +90 where the
obvious value spun the upper arm.

**Authored and sampled gestures (Claude's call).** A gesture is either *authored* (named poses and a
short key list, editable by hand, overridable per pose in a profile) or *sampled* (keys reduced from
an extracted or transferred action, tunable only by amplitude, limits and trimming). Orb's `idle`,
`wave`, `think`, `point` and `nod` have no pose source in this repo, so they enter as sampled.
Re-authoring one by hand is done only when a character needs a change sampled data cannot give.

### Character profile

One file per character, `characters/<name>/gestures.json`: body type, bone map (role to this rig's
bone or bones), amplitude scale overall and per role, per-role angle limits, pose overrides (Orb's
level upper arm in `turn_point_up`, because his helmet hides a raised arm), pole overrides, and the
list of extra gestures the character takes from the library, each with the clip name it is written
under. Orb's nine extras (cheer, clap, curious, dance, hop, no, oops, shrug, spin) go into the biped
library under those plain names; his profile writes them out as `orb_cheer` and so on, since his
shipped GLB uses those names. A character gets an extra only if its profile lists it.

### The engine

`scripts/gestures/` (a package) with a command-line entry run by Blender:

`Blender -b <rig.blend> --factory-startup -P scripts/gestures/apply.py -- --profile <file> --out <blend> [--only clip,clip]`

It builds the actions and NLA tracks to the contract above. Planting feet with temporary IK, baking,
removing the helpers and the twist guard move out of Shard's script into the engine. Rig measurements
(height, hip position, leg lengths) are read from the armature, not hard-coded.

It also has an **extract** mode: read an existing action from a rig and write it out in the
library's representation. This is how Orb's five older clips (which have no pose source in this
repo) and all sixteen of his actions get into the library, and it is the second half of the transfer
step.

### The transfer step

`scripts/gestures/transfer.py`: given a source armature with an animation (FBX, GLB or BVH) and a
bone map from its bones to a body type's roles, it

1. computes each source bone's rotation relative to the source rest pose, in armature space;
2. corrects for the difference between the two rest poses (for example T-pose arms to Orb's arms);
3. samples it onto the target roles, scaling root movement by the ratio of heights;
4. cleans up: trims, makes loops seamless, reduces keys, applies the profile's limits;
5. stores the result as a library gesture, so it is then applied like any other.

Extra source bones (fingers, twist bones, a 100-bone rig) are simply not mapped. The target rig
never gains bones.

### Stage 8

`animate-clips` changes to: write the character profile, apply the library, tune, preview, approve.
Its "retarget with Auto-Rig Pro Remap" line is replaced by the transfer step. Hand-keying stays as
the way to write a new gesture, into the library instead of a one-off script.

### Which rigs (Claude's call)

Phase 1 works on lean rigs only: deform bones, no controllers, no constraints, the kind
`make_rig.py` builds for Shard and Orb already has. It does not drive Auto-Rig Pro control rigs
(about 200 bones with FK/IK switches). `rig-character` gains one line saying so: a bending body that
is to use the library gets a lean rig; Auto-Rig Pro stays available for a character whose clips will
be keyed by hand. Changing stage 7's default is not part of this phase.

### Orb and Shard (Claude's call)

Both are finished and stay as they are. Their rebuild chains (`characters/shard/work/rebuild.sh`,
`characters/orb/work/rebuild_from_build.sh`) keep calling the old clip scripts, and those scripts
stay the source of truth for those two characters. Their gestures are copied into the library as
its first content and their new `gestures.json` files exist to prove the engine, not to rebuild
them. Moving either character onto the engine later is a separate job that reopens stage 8, with
the person's approval and the reviewer's PASS.

## Proof it works

1. **Round trip, no credits.** Rebuild Shard's eleven clips and Orb's `happy_hop` and
   `turn_point_up` from library data plus their profiles, on copies of the rigs from the main
   checkout, written to a scratch folder. Compare every bone's rotation at every frame with the
   approved actions. Pass: within 1 degree, and root within 1 mm. Nothing in either character's
   folder changes except the new `gestures.json`.
2. **Unit tests in `tests/`**, on a small armature built in the test itself (no model files): the
   contract (names, tracks, `idle` active, bone count unchanged), representation round trip (apply
   then extract gives the same data), chain spreading, height scaling, and the twist guard firing.
3. **Transfer, no credits.** Apply the round trip in reverse: transfer Orb's `wave` onto a test biped
   with different bone names, bone rolls and rest pose, and check the hands reach the same positions
   relative to body height.
4. **Transfer from Tripo, a spike, only after the person approves the spend.** One Tripo-rigged biped
   and one preset motion, exported and fitted onto Orb. Unknown until then, and to be inspected in the
   spike, not assumed: Tripo's bone names and count, its rest pose, the clip's file format and frame
   rate, and what the plan's credits cost.

## Left to the builder

- File formats and module layout inside `scripts/gestures/`.
- How loops are made seamless and keys reduced.
- Whether Shard's data is converted by hand or by extract mode.
- Preview rendering: reuse `characters/shard/work/preview_clips.py` as the starting point.

## Open, to check before use

- Licences of any free motion-capture library, before a file from one is stored in the repo.
- Whether the quadruped `happy_hop` and biped `happy_hop` should share anything beyond the name.
  Assumed: no.
