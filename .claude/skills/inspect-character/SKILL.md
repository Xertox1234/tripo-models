---
name: inspect-character
description: Check a character model (.glb, .gltf, .fbx or .blend) against the Learning Studio budgets and report what is over budget or broken. Stage 5 of the workshop flow, and usable alone with no gates. Use when asked to check, inspect, review or "look at" a character model, and before and after any change to one.
---

# Inspect a character

This skill works alone, with no gates: any model, any time, and it changes no STATUS.md. Only when the flow invokes it as stage 5 (the character's STATUS.md says `Next: inspect-character`) do the Entry check and Exit below apply.

## Entry check

Skip this when used alone.

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 4) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Set row 5 to `doing` and `Stage: 5 check`. Announce: "Stage 5, check: using inspect-character."
3. The model to check is the one on the `Current file:` line. If that file doesn't exist, say so before going on.

## Checklist

### Run the check

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
  -P scripts/check_character.py -- <model> --out characters/<name>/inspect/<label> \
  --face <screen|none> [--layout <file>]
```

- Use a label that says which file it is (`source`, `gen_v1`, `work`, `web`), so earlier results are not overwritten.
- `--face` comes from NOTES.md (`screen` or `none`; default `screen`, which needs a `FaceScreen` material with UVs and a layout file). Shape-key faces are not a face type here: the tutor cannot play them.
- `--layout <file>` names the face layout JSON when it isn't next to the model as `<model name>.layout.json` (for example `characters/<name>/work/<name>.layout.json` after the face stage; paths are from the repo root, where the check runs). Pass it whenever a layout file exists.
- `--no-render` skips the contact sheet when only numbers are needed. Budgets can be changed with `--max-tris`, `--max-tex` (default 1024), `--max-bones` and `--max-mb` (default 1.0). `--hero` raises the texture limit to 2048, for hero characters only.
- Run it headless in a shell, not through the Blender MCP: it replaces the open scene.
- The contact sheet needs the GPU (Metal). Inside the Claude Code sandbox Blender crashes at the render step after writing report.json, leaving the old contact sheet in place, so run it with the sandbox off. Check that `contact_sheet.png` has a new timestamp before reading it.

### Read the results

Read both files. Do not report from the numbers alone.

1. `report.json`:
   - `all_budgets_ok` and `budgets`: triangles, largest texture, bones, and file size (glTF only; 1 MB is the target after optimize.sh).
   - `learning_studio`: `standard_clips_missing`, `face`, `face_screen_material`, `face_screen_uvs`, `layout_file`, `face_ok` and `app_ready`. The tutor plays clips by exact name (a prefixed `orb_wave` does not count) and draws the screen face on a `FaceScreen` material, using its UVs and the layout file. A model can meet every budget and still not be app-ready.
   - `warnings`: strays, loose vertices, non-manifold edges, more than 4 bone influences, unapplied transforms, feet off the ground, off-centre, symmetry below 0.9, missing standard clips, no `FaceScreen`, no face UVs, no layout file.
   - `objects`: sorted by triangles, so the first few show where to reduce.
2. `contact_sheet.png`: top row textured, bottom row wireframe; columns front, back, left, top, three-quarter. Look for missing or floating parts, uneven arms, holes, dense wireframe areas, wrong facing (the front column must show the face).

### Independent review

Before calling a model ready, ask the `model-reviewer` subagent for a second opinion. Give it the report and contact sheet paths, plus the `source` report and any three.js screenshot. It is read-only and returns PASS or FAIL with evidence. Include its verdict in your report. If you disagree with it, say why rather than dropping it.

### Report

Lead with pass or fail, and say separately whether it is app-ready (`learning_studio.app_ready`). Then list, most important first: what is over budget and by how much, which objects carry the triangles, what is broken, missing standard clips and a missing `FaceScreen`. Give a suggested next step (in the flow, usually clean-up with `slim-mesh`). Attach or link the contact sheet.

### Know these readings

- A mesh with no parent, no armature and no material in a rigged model is reported as a stray and left out of framing (Orb had a 2 m Icosphere).
- Symmetry is measured to the surface. Decimated files score lower than their source (Orb: 0.918 source, 0.835 web), so compare against the source before treating it as a problem.
- After `optimize.sh`, rigid models have 0 bones (the skin is dropped and clips move nodes). That is expected.
- A fresh generation is expected to fail on clips, face and often budget; that is what the later stages fix.

## Exit

Only as stage 5 of the flow. A FAIL here is not a stop: the later stages fix what it found. Update STATUS.md:
- row 5: `done`, note the reviewer verdict and the main findings (for example `reviewer FAIL: 42k tris, no clips`);
- `Stage: 6 clean up`, `Next: slim-mesh`, `Waiting for: nothing`;
- `Current file:` stays the checked model (the check writes no new model).

Tell the person in one line what the check found and that clean-up comes next, then invoke `slim-mesh`.
