---
name: animate-clips
description: Stage 8 of the workshop flow, clips. Make the seven standard tutor clips with their exact names (idle, wave, think, point, nod, happy_hop, turn_point_up) plus the brief's extras, preview each one, and get the person's approval. Use when STATUS.md's Next is animate-clips, or when asked to animate a character or add or fix its clips.
---

# Animate the clips (stage 8)

Read `CLAUDE.md` for the clip names and rules. Work on the `Current file:` from the rig stage. The tutor plays clips by exact name (`frontend/src/components/tutor/avatarMachine.ts` in learning_studio): a prefixed `orb_wave` does not count.

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 7) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Set row 8 to `doing` and `Stage: 8 clips`. Announce: "Stage 8, clips: using animate-clips."
3. The rigged model is the one on the `Current file:` line (usually `work/<name>_rig.blend`). If that file doesn't exist, say so before going on. If `Waiting for:` names an approval, show the previews again and ask for it before anything else.

## Checklist

Track these as todos, one per clip.

### 1. List the clips

The seven standard clips, always: `idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`. Add every extra clip under "Must-have clips and poses" in the brief. Save the work copy as `work/<name>_clips.blend` before changing anything.

What each standard clip is for in the tutor:
- `idle`: a gentle loop (breathing, a small bob); it plays most of the time, so keep it calm and seamless.
- `wave`: a greeting with one hand.
- `think`: hand to chin or head tilt, held.
- `point`: points to the side, at the lesson content.
- `nod`: a yes.
- `happy_hop`: a small celebration hop from a crouch, arms up.
- `turn_point_up`: turns away to point up (at something above the lesson).

### 2. Make each clip

Clips come from the gesture library (`scripts/gestures/`, see its bullet in `CLAUDE.md`), not from hand-keying in Blender.

- **Write the profile**, `characters/<name>/gestures.json`: the body type (`biped` or `quadruped`, in `scripts/gestures/bodies/`), the rig's name, which bone plays each role, and `clips`: the seven standard clips plus the brief's extras, each mapped to a gesture in `scripts/gestures/library/<body>/`. `characters/shard/gestures.json` and `characters/orb/gestures.json` are the worked examples. A rig whose rest pose is not the body type's reference pose is handled by the engine; a twist it cannot see (a hand turned about its own length) goes in the profile's `rest_correction`.
- **Apply it:** from the repo root, `Blender -b --factory-startup characters/<name>/work/<name>_rig.blend --python-exit-code 1 -P scripts/gestures/apply.py -- --profile characters/<name>/gestures.json --out characters/<name>/work/<name>_clips.blend`. It prints each clip's frames and any optional roles the rig lacks, and stops without saving when the profile or the rig is wrong.
- **Tune through the profile**, then apply again: `scale` (how big each role's turns are; `all` resizes every role's turns and the root's movement but not which way the character faces, which is `scale.root`), `limits` (a role's allowed range), `overrides` (one clip's pose changed for this character), `pole` (which way the knees and elbows bend when a limb is placed). Never edit the actions by hand: the next apply replaces them.
- **A gesture the library lacks:** write it as a new file in `scripts/gestures/library/<body>/` (authored: named poses of turns per role, then keys; keep every turn under 180 degrees from one key to the next, with a key in between for a bigger one), or bring a source animation in with `scripts/gestures/transfer.py` (FBX, GLB, BVH or .blend, with a map from roles to the source's bones; `--action` when the file has several). `transfer.py` and `extract_cli.py` refuse to replace a library gesture unless given `--force`. A Tripo motion needs a Tripo-rigged copy of the model and spends credits, so ask first.
- **A body type the library lacks** (floating, six legs): add `scripts/gestures/bodies/<type>.json` first, then its gestures.
- One action per clip, named exactly as listed, each pushed to its own NLA track of the same name (muted), so the glTF exporter writes every clip (`export_animation_mode="ACTIONS"`). Set `idle` as the active action at the end, and reset the pose to rest.
- Loops (`idle`) start and end on the same pose. One-shots start and end near the rest pose, so the tutor can blend between them.
- Keep the hands and raised arms visible from the front. On Orb a raised arm hid behind the big helmet (145 to 160 degrees vanished), so his profile overrides `turn_point_up` with a level upper arm and the forearm straight up; the library's own pose raises the arm to 150 degrees. Check every pose from the front camera.
- For a rigid rig, key only bone rotations and the root's location; there are no weights to fix.

### 3. Preview

For each clip, render a strip of 4 to 6 frames across the clip from the front (three-quarter for `turn_point_up`) into `work/clips/<clip>.png`, with the clip name and frame numbers on the frames: from the repo root, `Blender -b --factory-startup characters/<name>/work/<name>_clips.blend -P scripts/gestures/preview.py -- characters/<name>/work/clips [clip ...]` draws a front row and a three-quarter row per clip. Render with the sandbox off (Blender needs the GPU). A short video per clip is fine instead, when motion matters more than poses.

### 4. Approval stop

Set `Waiting for: approval of the clips`. Show every `work/clips/<clip>.png` and ask with AskUserQuestion: approve all, or which clips to redo and why. Redo those, re-render their previews, and ask again until they say yes to these clips. Record the date.

### 5. Check

Run the check from `inspect-character` on `work/<name>_clips.blend` (label `clips`, `--face` from NOTES.md). `learning_studio.standard_clips_missing` must be `[]`. Read the contact sheet as well: the rest pose must still be the rest pose. A missing face is expected here; it comes next.

## Exit

Update STATUS.md:
- row 8: `done`, note the clips and the approval (for example `7 standard + wave_big, approved 2026-12-12`);
- `Stage: 9 face`, `Next: add-face`, `Waiting for: nothing`;
- `Current file: work/<name>_clips.blend`.

Tell the person in one line that the clips are in and the face comes next, then invoke `add-face`.
