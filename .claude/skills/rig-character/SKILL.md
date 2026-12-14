---
name: rig-character
description: Stage 7 of the workshop flow, rig. Give a cleaned-up character an armature the tutor can animate: a simple armature with parts parented to bones for a rigid robot or floating character, Auto-Rig Pro for a bending body. Use when STATUS.md's Next is rig-character, or when asked to rig a character.
---

# Rig the character (stage 7)

Read `CLAUDE.md` for the budgets and rules. Work on the `Current file:` from clean-up; never on `gen/` or `source/`. This stage only adds the skeleton. Clips, the face and the web export come in later stages. There is no approval stop here: how to rig is Claude's call, made from the brief.

## Shared library first

For a generated character, run this stage with the shared library instead of writing a `work/make_rig.py`: `.venv/bin/python scripts/stages/run.py <name> rig`. It reads `characters/<name>/character.toml` (see `scripts/stages/README.md`; copy the closest of characters/joe, shard2 or alto2 and edit it). It builds `[rig] bones` (mirrored sides, chains), weights them with `heat` or a `voxel` proxy (use voxel for Meshy meshes: heat failed on Shard2's ruff and Alto2's body), applies the `fix` rules, limits to 4 influences and saves `work/<file>_rig.blend`. Place joints from probed landmarks, then test poses as below. Tune the config and re-run; add a one-off only as an `extra` hook (face) or a `fix` rule (rig). Write by hand only what the library can't do, and note why in NOTES.md. Trial runs go to `--out characters/<name>/work/lib_test`; compare builds with `scripts/stages/compare.py`. The checks, review and approvals below still apply.

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 6) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Set row 7 to `doing` and `Stage: 7 rig`. Announce: "Stage 7, rig: using rig-character."
3. The model to rig is the one on the `Current file:` line (usually `work/<name>_slim.blend`). If that file doesn't exist, say so before going on. If `Waiting for:` names an approval, ask for it before anything else.

## Checklist

Track these as todos.

### 1. Pick the rig from the brief

Read the body type in `concept/brief.md` and NOTES.md, and save the work copy as `work/<name>_rig.blend` before changing anything (Blender MCP).
- **Rigid robot:** a simple armature, and every part parented to a bone (parent type Bone), with no skin weights and no armature modifier (CLAUDE.md "Rigid parts"). This is the cheapest rig and what Orb uses (`OrbRig`).
- **Floating or no legs:** the same as a rigid robot, with no leg bones; the root bone carries the bob and the hop.
- **Bending body:** Auto-Rig Pro (Smart, then Match to Rig, then bind with its skinning). Use the humanoid or quadruped preset that fits the brief. A character whose clips come from the gesture library needs a lean rig (no constraints or controllers, at most 60 bones; the library keys the deform bones directly), as in `characters/shard/work/make_rig.py`; the library does not drive Auto-Rig Pro's control rig.

If the body type is missing or unclear, ask the person before rigging; that is a gap in the brief, not Claude's call.

### 2. Build the armature

- One `root` bone at the origin on the floor, then the spine or torso, head, and the limbs the brief needs. Name bones as Orb does (`torso`, `head`, `shoulder.L`, `elbow.L`, `hand.L`, ...) with `.L` and `.R` suffixes, so clips and mirroring work.
- Keep the bone count small: well under 60 (Orb has about 20). Leave out face bones; the face is a screen face or none (stage 9).
- Bones follow the model's own joints: put each pivot where the part should turn (shoulder at the top of the arm, not its middle).
- Rest pose: the A-pose the model was made in. The character stands on z = 0, centred, facing -Y.

### 3. Attach the parts

- **Rigid:** parent each part to the bone it moves with, keeping its transform (`parent_set(type="BONE", keep_transform=True)`). A part that should never move goes on `root`. Check that no part is left unparented: the check reports it as a stray.
- **Bending (Auto-Rig Pro):** bind, then limit to 4 influences per vertex and normalise (Weights > Limit Total, 4; Normalize All). glTF keeps only 4, so more come out wrong in the browser.
- Keep part and material names (`FaceScreen` and any the app looks up by name).

### 4. Test the poses

Turn each limb bone through its range in pose mode (Blender MCP) and look from the front and side: no part left behind, no part turning about the wrong point, and for a bending body no collapsing at the elbows, knees or shoulders. Fix pivots or weights, then reset to the rest pose.

### 5. Check

Run the check from `inspect-character` on `work/<name>_rig.blend` (label `rig`, `--face` from NOTES.md, `--no-render` is fine until the last pass). Read `report.json`:
- `budgets.bones.ok` is true (60 or fewer bones);
- `verts_over_4_influences` is 0 on every object (a rigid rig has no weights, so it is 0 already);
- `summary.stray_objects` is empty, and no `Stray object` warning.

Then run it once with the render and look at the contact sheet: every part where it was. Missing clips and face are expected here.

## Exit

Update STATUS.md:
- row 7: `done`, note the rig type and bone count (for example `rigid, 21 bones, parts parented`);
- `Stage: 8 clips`, `Next: animate-clips`, `Waiting for: nothing`;
- `Current file: work/<name>_rig.blend`.

Tell the person in one line which rig it got and that the clips come next, then invoke `animate-clips`.
