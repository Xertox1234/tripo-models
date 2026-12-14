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

- **Start from a template (default):** `.venv/bin/python scripts/stages/run.py <name> clips` builds the 7 standard clips and the config's extras from `[clips] template` in `character.toml` (`biped_long_arm` from Joe, `biped_stocky` from Alto2, `biped_chibi` from Orb2, `quadruped` from Shard2; see `scripts/stages/README.md`). Pick the template whose body is nearest: the log names the nearest by head and arm proportions. Tune the personality with `tempo`, `amplitude` and `bounce`; add one-off clips with an `extra` script.
- **Read the check:** the run writes `work/<file>_clips_check.json`, and warnings appear in the log. They cover rest start and end, the idle loop, an arm through the head or torso, a hand hidden behind the head from the front, and foot slide. Fix every warning before the previews: try another template (`--template`), adjust the pose in an `extra` script, or, if a pose is wrong for this body type, copy the template to a new one.
- **A source animation exists** (motion from another skeleton: a Tripo motion, a mocap or library file in FBX, GLB, BVH or .blend): bring it in with the gesture library (`scripts/gestures/`, its bullet in `CLAUDE.md`). `transfer.py` fits it onto the body type's roles and stores it as a gesture in `scripts/gestures/library/<body>/`; `apply.py` with a `characters/<name>/gestures.json` profile (worked examples: `characters/orb/gestures.json`, `characters/shard/gestures.json`) writes it onto the rig. `extract_cli.py` records an existing clip as a gesture, so a tuned clip can be reused on another character. Both refuse to replace a library gesture without `--force`. A Tripo motion needs a Tripo-rigged copy of the model and spends credits, so ask first. Auto-Rig Pro Remap is the other route for a bending body; clips made for humans suit human proportions only (kb/rigging/clip-templates.md). Either way, layer the result on the character's own idle and run the clip check on it.
- One action per clip, named exactly as listed, each on its own muted NLA track of the same name (the template engine and `apply.py` both do this), so the glTF exporter writes every clip (`export_animation_mode="ACTIONS"`). `idle` is left active at rest.
- Loops (`idle`) start and end on the same pose. One-shots start and end near the rest pose, so the tutor can blend between them.
- Keep the hands and raised arms visible from the front. On Orb a raised arm hid behind the big helmet, so the chibi template raises arms out to the side. The check flags hidden hands, but still look at every pose from the front camera.
- For a rigid rig, key only bone rotations and the root's location; there are no weights to fix.

### 3. Preview

For each clip, render a strip of 4 to 6 frames across the clip from the front (three-quarter for `turn_point_up`) into `work/clips/<clip>.png`, with the clip name and frame numbers on the frames: from the repo root, `Blender -b --factory-startup characters/<name>/work/<name>_clips.blend -P scripts/gestures/preview.py -- characters/<name>/work/clips [clip ...]` draws a front row and a three-quarter row per clip. Render with the sandbox off (Blender needs the GPU). A short video per clip is fine instead, when motion matters more than poses.

### 4. Approval stop

Look at every `work/clips/<clip>.png` yourself and fix what is wrong before going on. **The person approves the clips on the review sheet at stage 12, together with the face and the glow** (one sheet, one question; Will, 2026-12-14), so there is no stop here unless the person asks to see the clips now. Show them in one line ("10 clips built, previews in work/clips/; you'll approve them on the review sheet").

### 5. Check

Run the check from `inspect-character` on `work/<name>_clips.blend` (label `clips`, `--face` from NOTES.md). `learning_studio.standard_clips_missing` must be `[]`. Read the contact sheet as well: the rest pose must still be the rest pose. A missing face is expected here; it comes next.

## Exit

Update STATUS.md:
- row 8: `done`, note the clips and `approval on review sheet` (for example `7 standard + wave_big, approval on review sheet`);
- `Stage: 9 face`, `Next: add-face`, `Waiting for: nothing`;
- `Current file: work/<name>_clips.blend`.

Tell the person in one line that the clips are in and the face comes next, then invoke `add-face`.
