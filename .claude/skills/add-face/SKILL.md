---
name: add-face
description: Stage 9 of the workshop flow, face. Give the character the face the tutor draws: a FaceScreen mesh with front-projected UVs and a layout file for a screen face, or nothing for a character with no face. Get the person's approval of the expressions in the viewer. Use when STATUS.md's Next is add-face, or when asked to add or fix a character's face.
---

# Add the face (stage 9)

Read `CLAUDE.md` for the rules. Work on the `Current file:` from the clips stage. The tutor draws the face itself at runtime (`@tutor/faceScreen` in learning_studio, found by `avatarScene.ts`): the model supplies only a surface to draw on, named `FaceScreen`, with UVs, plus a layout file saying where the eyes go. Modelled eyes and faces that move with the mesh are not a face type here (no shape keys: the tutor cannot play them).

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 8) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Set row 9 to `doing` and `Stage: 9 face`. Announce: "Stage 9, face: using add-face."
3. The model is the one on the `Current file:` line (usually `work/<name>_clips.blend`). If that file doesn't exist, say so before going on. If `Waiting for:` names an approval, show the viewer again and ask for it before anything else.
4. Read the face type from NOTES.md and `concept/brief.md`: `screen` or `none`.

## Shared library first

For a generated character, run this stage with the shared library instead of writing a `work/make_face.py`: `.venv/bin/python scripts/stages/run.py <name> face`. It reads `characters/<name>/character.toml` (see `scripts/stages/README.md`; copy the closest of characters/joe, shard2 or alto2 and edit it). For face `screen` it fits a superellipse visor panel to the head (`[face] centre`, `half`, `n`, `gap`, optional notch and eye sockets), gives it the matte FaceScreen material (roughness 0.85, specular 0; Joe's standard, which replaces the glossy base described below) and front UVs, weights it (`copy` from the body or rigid on the `head`), runs the `extra` hook, and writes `work/<file>_face.blend` and `work/<file>.layout.json`. The viewer approval stop still applies. Tune the config and re-run; add a one-off only as an `extra` hook (face) or a `fix` rule (rig). Write by hand only what the library can't do, and note why in NOTES.md. Trial runs go to `--out characters/<name>/work/lib_test`; compare builds with `scripts/stages/compare.py`. The checks, review and approvals below still apply.

## Checklist

Follow the part for the character's face type.

### Face `none`

The approved brief chose no face, so there is nothing to build and no approval stop. Run the check with `--face none` on the current file and confirm `face_ok` is true. Set row 9 to `skipped (no face in brief)`, leave `Current file:` as it is, and go to the Exit.

### Face `screen`

Track these as todos. `characters/orb/work/make_tutor_v3.py` sections 4 and 5 are the worked example; read them before starting.

#### 1. Make the FaceScreen

Save the work copy as `work/<name>_face.blend` before changing anything (Blender MCP), with the rig in its rest pose.
- **The surface:** the part of the head where the face shows. When the model has one (a visor, a screen, a glass panel), split those faces off into their own object; Orb's visor glass was split from `OrbHeadShell` by material and by facing the front (`y < -0.12`). Delete the vertices left loose by the split, or they stretch the UV box. When the model has none, add a separate panel that follows the face's curve, slightly in front of the head.
- Name the object and its mesh `FaceScreen`, and keep it parented to the head bone, so it moves with the head in every clip.
- **The material**, also named `FaceScreen`: a dark glossy base (base colour near black, roughness about 0.08, clearcoat 1). The app sets the emissive face texture itself; give it no texture.

#### 2. Give it UVs

- One UV layer on the FaceScreen, a front projection in world space at rest: u across the screen and v up, each from 0 to 1 over the screen's width (x) and height (z). The viewer sees the character from -Y, so the character's left (+x) is on the viewer's right and u grows with x. glTF flips v, so the app reads v from the top; that is expected.
- Remove the UV layers from every other mesh that has no image texture, as Orb's script does, so the export stays small. Keep the UVs of any textured part: without them its texture breaks.

#### 3. Write the layout

Write `work/<name>.layout.json` with four numbers, as in `characters/orb/work/v3/orb.layout.json`:
- `uvAspect`: the screen's width / height (world units);
- `eyeU`: each eye's distance from the screen's centre line, as a fraction of the width;
- `eyeV`: the eyes' height above the screen's bottom, as a fraction of the height;
- `eyeRadiusV`: the eye's half-height, as a fraction of the height.

Take the eye position and size from the modelled eyes when there are any (Orb's came from the bounding boxes of `OrbEye.L` and `OrbEye.R`), otherwise from the brief's eye placement. Then remove the modelled eyes, which the drawn face replaces.

#### 4. Going back

If this stage changed a part that clean-up reduced (split the head, removed the eyes), that is the "Going back" rule: set row 6 to `reopened (by add-face: face stage changed <parts>)`, run the check (label `face`) and the `model-reviewer` on the new file, and set row 6 `done` again once it passes. A `reopened` row is this stage's to finish: if a session resumes here, carry on in add-face; do not hand it to slim-mesh.

#### 5. Approval stop

Export a preview GLB from the work copy to `work/<name>_face.glb` with the export call from `export-character` (no `optimize.sh` needed). Open it in the viewer: serve the repo root with `python3 -m http.server 8765`, then `http://localhost:8765/scripts/viewer/index.html?glb=/characters/<name>/work/<name>_face.glb&layout=/characters/<name>/work/<name>.layout.json&framing=bust`. Build the viewer first with `bash scripts/viewer/build.sh`, every time (it bundles Learning Studio's tutor code, which may have changed). Click through every expression button and save a screenshot of each to `work/face/<expression>.png`.

Look at every screenshot yourself: eyes centred on the screen, the right size, nothing cut off. **The person approves the face on the review sheet at stage 12, together with the clips and the glow** (Will, 2026-12-14), so there is no stop here unless the person asks to see the face now. Tell them in one line that the face is in and where the screenshots are.

#### 6. Check

Run the check from `inspect-character` on `work/<name>_face.blend` (label `face`) with `--face screen --layout characters/<name>/work/<name>.layout.json` (the check runs from the repo root). `learning_studio.face_ok` must be true: a `FaceScreen` material, UVs on it, and the layout file found. Read the contact sheet: the screen is on the front, nothing else moved.

## Exit

Update STATUS.md:
- row 9: `done`, note the face and `approval on review sheet` (for example `FaceScreen + work/<name>.layout.json, approval on review sheet`), or `skipped (no face in brief)`;
- `Stage: 10 export`, `Next: export-character`, `Waiting for: nothing`;
- `Current file: work/<name>_face.blend` (unchanged for face `none`).

Tell the person in one line that the face is done and the export comes next, then invoke `export-character`.
