---
name: export-character
description: Stages 10 to 12 of the workshop flow, export, check again and viewer. Export the finished character from Blender, run optimize.sh, re-check it against the budgets and the app, prove the face and clips work in the tutor viewer, then hand it over to Learning Studio the way the person chooses. Use when STATUS.md's Next is export-character, or when asked to export a character or hand it to Learning Studio.
---

# Export, check and hand over (stages 10 to 12)

Read `CLAUDE.md` for the budgets and rules. Work from the `Current file:` the face stage left (usually `work/<name>_face.blend`). Never edit `gen/` or `source/`. Learning Studio is someone else's repo: back up before replacing anything there, and never commit in it.

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 9) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Resume at the first of rows 10 to 12 that is not `done`: a session that stopped during the check or the viewer does not export again. If `Waiting for:` names the hand-over, skip to the approval stop and ask again.
3. Set that row to `doing` and `Stage:` to match. Announce it, for example "Stage 10, export: using export-character." (Announce 11 and 12 the same way when they start.)
4. Stage 10 exports from the face stage's `.blend` (row 9's file, usually `work/<name>_face.blend`), never from a web GLB. Stages 11 and 12 work on the `Current file:` stage 10 left. If the file a stage needs doesn't exist, say so before going on.
5. Read the face type from NOTES.md and `concept/brief.md`: `screen` (a `work/<name>.layout.json` must exist) or `none`.

## Shared library first

For a generated character, run this stage with the shared library instead of writing a `work/make_export.py`: `.venv/bin/python scripts/stages/run.py <name> fit-export`. It reads `characters/<name>/character.toml` (see `scripts/stages/README.md`; copy the closest of characters/joe, shard2 or alto2 and edit it). It decimates the body (symmetric collapse), re-marks sharp edges, tidies weights, exports with every clip and runs `QUANTIZE_NORMAL=8 scripts/optimize.sh --plain`, bisecting the ratio for the largest file at or under `[export] target_mb` (0.98 MB), about 40 s. It writes `export/<file>_web_plain.glb`; copy the layout next to it. This replaces steps 1 to 3 of stage 10 and the plain re-export in stage 12 step 5. Tune the config and re-run; add a one-off only as an `extra` hook (face) or a `fix` rule (rig). Write by hand only what the library can't do, and note why in NOTES.md. Trial runs go to `--out characters/<name>/work/lib_test`; compare builds with `scripts/stages/compare.py`. The checks, review and approvals below still apply.

## Checklist

Track these as todos.

### Stage 10: export

1. **Bake first.** Apply any modifier still live on a mesh (Decimate, Data Transfer) in the work copy. A live Data Transfer makes the glTF exporter re-evaluate it on every animation frame, which takes minutes.
2. **Export from Blender** (Blender MCP), with modifiers applied and every clip:

   ```
   bpy.ops.export_scene.gltf(filepath=".../work/<name>_reduced.glb", export_format="GLB",
       export_apply=True, export_animations=True, export_animation_mode="ACTIONS",
       use_visible=True)
   ```

   `use_visible=True` matters: it leaves out the hidden `_original` and test copies kept in the .blend.
3. **Optimize:** `scripts/optimize.sh characters/<name>/work/<name>_reduced.glb characters/<name>/export/<name>_web.glb`. Validation must show no errors (info lines about `EXT_meshopt_compression` and an unused buffer are normal). It keeps parts and the FaceScreen's UVs (`--join false --prune-attributes false`), but it still merges identical materials: check that every material the code finds by name (`FaceScreen` above all) is still there.
4. **Layout:** for face `screen`, copy `work/<name>.layout.json` to `export/<name>.layout.json`, next to the web GLB. The tutor loads it beside the GLB.
5. If a build script regenerates this model (Orb's `art/robot/build_orb.py` `export_glb()` did), it will overwrite the reduced file: say so in NOTES.md.
6. Set row 10 `done` with the size (`export/<name>_web.glb, 0.39 MB`) and `Current file: export/<name>_web.glb`.

### Stage 11: check again

1. Run the check from `inspect-character` on the web file (label `web`), with the sandbox off so the contact sheet renders:
   `Blender -b --factory-startup -P scripts/check_character.py -- characters/<name>/export/<name>_web.glb --out characters/<name>/inspect/web --face <screen|none> [--layout characters/<name>/export/<name>.layout.json]`
   Check the contact sheet's timestamp before reading it.
2. Compare with the stage 5 report (`inspect/source` for an imported model, `inspect/gen_v<n>` or `inspect/work` for a generated one): triangles under 30,000, file under 1 MB, the same clip names, the same named parts, the contact sheets side by side. `learning_studio.app_ready` must be true (`standard_clips_missing` empty and `face_ok` true). A file under budget but not `app_ready` is not ready.
3. Ask the `model-reviewer` subagent to review `inspect/web` against the stage 5 report. Fix the blocking issues and re-check until it returns PASS, or explain to the person why a FAIL item is acceptable and get their yes.
4. Set row 11 `done` with the numbers and the reviewer's verdict (`26,510 tris, app_ready, reviewer PASS`).

### Stage 12: viewer

1. Build the viewer, every time: `bash scripts/viewer/build.sh` (a few seconds). It bundles Learning Studio's own three and tutor code, so what works here works in the app's scene; an old build would miss changes made there since.
2. Serve the repo root with `python3 -m http.server 8765` and open `http://localhost:8765/scripts/viewer/index.html?glb=/characters/<name>/export/<name>_web.glb&layout=/characters/<name>/export/<name>.layout.json` (leave `layout` out for face `none`). Headless Chrome needs the sandbox off; `tests/test_viewer.sh` shows the call.
3. Read the `#status` JSON the viewer writes: `ready` true, `missing` empty, and for face `screen` `faceMaterials` at least 1. Click every gesture and, with a face, every expression and speak.
4. Save a screenshot to `characters/<name>/inspect/web/viewer.png` (the reviewer reads `inspect/**/viewer*.png`) and look at it: the whole character is in frame and the face is drawn on the screen, not just a dark material.
5. **Check `extensionsRequired` in the status.** Learning Studio's loader (`avatarScene.ts`) has no `MeshoptDecoder`; check with `grep -n setMeshoptDecoder ~/projects/learning_studio/frontend/src/components/tutor/avatarScene.ts`. If the file requires `EXT_meshopt_compression` and the app has no decoder, the app cannot load it. Tell the person and let them choose, in the hand-over question below:
   - the app gets `setMeshoptDecoder(MeshoptDecoder)` on its GLTFLoader: a Learning Studio code change, made only if they say so, never committed; or
   - hand over an uncompressed file: `scripts/optimize.sh --plain characters/<name>/work/<name>_reduced.glb characters/<name>/export/<name>_web_plain.glb` (the same optimize with no meshopt compression), then check it again (stage 11 steps 1 and 2, and still under 1 MB) and in the viewer (`extensionsRequired` must not list `EXT_meshopt_compression`).

### Review sheet

Add `[review]` to `character.toml` if it is missing (`app` = the app's character key once it is in the app, else leave it out; `strengths = [0, 0.4, 0.8]`), then run `.venv/bin/python scripts/stages/run.py <name> review` (about 20 s). It writes `inspect/review_sheet.png`: the web GLB drawn with the app's own tutor code, with the glow at each strength on the app's dark and light pages, every face expression, and every clip at 6 moments. Read it yourself first: faces centred, no clip passing an arm through the head, glow not washing out the body. Headless Chrome is blocked by auto mode in remote sessions; there, ask the person to run the command in Terminal and say "done".

### Approval stop: review sheet and hand-over

Set `Waiting for: review sheet and hand-over`. Show `review_sheet.png`, the numbers and the reviewer's verdict, and ask with AskUserQuestion, every time (never reuse an earlier answer):
1. **Clips, face and glow:** approve all three, or what to redo. Suggest a glow strength from the sheet (bright white seams wash out a dark body above about 0.2; colours hold to about 0.4). A clip redo reopens row 8 (`reopened (by export-character: <clip> redo)`), a face redo row 9; fix there, export again, and show a new sheet. Record the approval and the chosen strength in rows 8, 9 and 12, with the date.
2. **Hand-over:**
- **Replace in Learning Studio:** back up `~/projects/learning_studio/frontend/src/assets/tutor/robot.glb` and `robot.layout.json` first (copy each to `<file>.bak-<date>` beside it, and say where), then copy the web GLB and layout over them;
- **Stage on U34Bolt:** check the drive is mounted (`[ "$(df -P /Volumes/U34Bolt 2>/dev/null | awk 'NR==2{print $6}')" = /Volumes/U34Bolt ]`), then copy both into `/Volumes/U34Bolt/learning_studio/<name>/`;
- **Pull request in Learning Studio** (only when the person asks for it): the files on a branch in a learning_studio worktree, with `review_sheet.png`, the numbers and the reviewer's verdict in the PR description;
- **Hold it:** copy nothing.

**A merge is the approval (Will, 2026-12-14).** When the hand-over is a pull request and the person merges it before answering question 1, that merge is their approval of the clips, face and glow as shown in the PR. Check it with `gh pr view <N> --json state,mergedAt,mergedBy` (or `python3 scripts/status_check.py --prs`), then record in rows 8, 9 and 12 `approved by merging PR #<N>, <merge date>` plus the glow strength the PR set, and finish the Exit. Until it is merged or answered, keep `Waiting for: review sheet approval or the merge of PR #<N>`. A PR closed without merging is not an approval: ask again.

Include the meshopt choice from stage 12 step 5 when it applies. The glow strength goes into the character's kit in Learning Studio's `avatarScene.ts` (`bloom: { strength, radius: 0.4, face: 0.5 }`) and its guard test in `tutorBloom.test.ts`, as in learning_studio PR #177. Never commit in learning_studio unless the person chose the pull request (then only on its own branch, never on main); otherwise say what changed there so the person can commit it themselves. Stage 12 is done once they have chosen and the copy is made, or they have said to hold it. Record the choice and the date.

## Exit

Update STATUS.md:
- row 10: `done`, the export file and its size;
- row 11: `done`, the numbers and `reviewer PASS`;
- row 12: `done`, the viewer result and the hand-over (for example `viewer OK, inspect/web/viewer.png; replaced robot.glb (backup robot.glb.bak-2026-12-12), 2026-12-12` or `held, 2026-12-12`);
- `Stage: complete`, `Next:` `none` (the flow ends), `Waiting for: nothing`;
- `Current file: export/<name>_web.glb` (or `export/<name>_web_plain.glb` if that is the one handed over).

Tell the person in one line that the character is finished and where it went. The flow ends here: there is no next skill.

## Lessons from Orb (Dec 2026)

- optimize.sh alone only took Orb to 139k triangles; reduce in Blender first (`slim-mesh`).
- optimize's join merged OrbEye.R into OrbEye.L and the torso into the neck; hence `--join false`.
- optimize merged OrbShell into OrbBody (identical materials). Watch for materials the code finds by name.
- Pruning attributes stripped the FaceScreen's UVs (the face texture only exists at runtime); hence `--prune-attributes false`.
- `orb_web.glb` is meshopt-compressed and the app's `robot.glb` is not; the app has no MeshoptDecoder, so the meshopt file would not load there as it stands.
