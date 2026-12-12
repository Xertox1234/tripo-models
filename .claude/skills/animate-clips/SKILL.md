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

- **A source animation exists** (a mocap or library clip for a bending body): retarget it with Auto-Rig Pro Remap onto the rig, then clean it up and trim it.
- **No source:** key it by hand on the rig. `characters/orb/work/make_tutor_v3.py` is the worked example:
  - section 1 renames existing actions to the standard names, along with their NLA tracks and strips (an existing `orb_wave` becomes `wave`);
  - section 2 keys `happy_hop` and `turn_point_up` as a few poses of world-axis turns per bone, from a standing pose, with the root lifted for the hop.
- One action per clip, named exactly as listed, each pushed to its own NLA track of the same name (muted), so the glTF exporter writes every clip (`export_animation_mode="ACTIONS"`). Set `idle` as the active action at the end, and reset the pose to rest.
- Loops (`idle`) start and end on the same pose. One-shots start and end near the rest pose, so the tutor can blend between them.
- Keep the hands and raised arms visible from the front. On Orb a raised arm hid behind the big helmet (145 to 160 degrees vanished), so `turn_point_up` uses a level upper arm with the forearm straight up. Check every pose from the front camera.
- For a rigid rig, key only bone rotations and the root's location; there are no weights to fix.

### 3. Preview

For each clip, render a strip of 4 to 6 frames across the clip from the front (three-quarter for `turn_point_up`) into `work/clips/<clip>.png`, with the clip name and frame numbers under the frames. Render with the sandbox off (Blender needs the GPU). A short video per clip is fine instead, when motion matters more than poses.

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
