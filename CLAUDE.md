# Tripo models: character workshop

This folder is where 3D characters for the Learning Studio tutor are made. They are made here, then exported as web-ready GLBs. Blender 5.3 is the core tool.

## Targets for every character

- **Size budget:** under 30,000 triangles, textures at most 1,024 px (2,048 only for a hero), under 60 bones, and a GLB under 1 MB after `scripts/optimize.sh`.
- **Standard clip names:** `idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`. These are the names the tutor's state machine uses (`frontend/src/components/tutor/avatarMachine.ts` in learning_studio). Extra clips are fine.
- **Pose and placement:** stand on z = 0, centred on the origin, facing -Y in Blender (glTF +Z forward).
- **Rigid parts:** a robot's parts are parented to bones, with no skin weights. Reduce such parts with Decimate, not Quad Remesher; they never bend.

## Tools

- **Blender:** `/Applications/Blender.app/Contents/MacOS/Blender` (not on PATH).
- **Add-ons:** Auto-Rig Pro 3.79 (rigging, Remap retargeting), Quad Remesher 1.4 (licensed, for deforming parts), Tripo Bridge 1.1 (installed, unused: Tripo left the pipeline 2026-12-14). Twelve more are installed (ND, Fluffy Maker, Decal Beast, Cartoon VFX and others); before using any add-on, read `kb/blender/addon-guide.md`: some buttons need `'INVOKE_DEFAULT'`, modal ones need the mouse and do nothing from a script, and fur, decals, procedural shaders and volumes don't survive glTF export. Fabric Simulation needs Windows + NVIDIA, so it can't run on this Mac.
- **Blender MCP (Blender Lab):** runs code in the open Blender. After `read_homefile`, importers need `bpy.context.temp_override(window=..., area=..., scene=..., view_layer=...)`.
- **Quad Remesher quirk:** output comes back unparented with the wrong transform. Copy `matrix_world` from the source object.
- **Generation (defaults decided 2026-12-13):** images (concepts, 4-view turnaround sheets, single views) come from Nano Banana 3 on Runware (`google:gemini-nano-banana@3`); 3D models from Meshy 7.5 on Runware (`meshy:meshy@7.5`, `meshy-n1` texture, 3 or 4 views as Runware images, about $1.20 each). The bake-offs are in `characters/bakeoff/` and `characters/gorilla/PROMPTS.md`. Tripo is no longer used (Will, 2026-12-14); its old notes are in `kb/tripo/fallback.md`. Other Runware 3D models (Rodin Gen-2, Hunyuan 3D, TRELLIS.2, SAM 3D) only when the person chooses them.
- **Knowledge base (`kb/`, since 2026-12-13):** read `kb/README.md` before any generation. It holds what we know about Nano Banana 3 (`kb/nb3/`: prompting, layers, recipes), market demand and licensing (`kb/market/`), papers and sources, each claim tagged verified/tested/community/inferred. `python3 kb/kb.py search <words>` searches notes and every logged run; `kb.py show <run>` prints a past prompt in full.
- **Generation calls:** make every Runware call (NB3 images, Meshy models) with `python3 scripts/gen/runware.py run JOB.json` on the Mac, not the Runware MCP: it submits async, polls, downloads into the character folder, and logs the run with the real cost (verdict `pending`); then `python3 kb/kb.py verdict ID picked|good|mixed|rejected --result "..."`. `--dry-run` prints the request; `resume JOB.json` picks up a run that was cut off; `balance` shows the account. The job file format is in the script's docstring; the key is in the Keychain item `runware`. Use the MCP only for `model_schema` lookups.
- **Prompts log:** every generation is logged as a run in `kb/log/runs.jsonl` with `python3 kb/kb.py log run.json` (the script does this for you; log by hand only for runs made another way) (model, settings, references with roles, the prompt word for word or a template id, task and image UUIDs, cost, file, verdict, what it got right and wrong, tags), and a round's lessons as a `lessons` run. `characters/<name>/PROMPTS.md` stays the readable story of the character (research, rounds, choices). Each new round starts from `kb.py lessons` and the newest research. `new-character` has the details.

## Scripts

- **Shared stage library:** `.venv/bin/python scripts/stages/run.py <name> slim|rig|face|fit-export` runs stages 6, 7, 9 and 10 headless from `characters/<name>/character.toml` (`scripts/stages/README.md`); `run.py <name> clips` makes stage 8 from a body-type template (`[clips] template`, extras, tempo/amplitude/bounce) and checks every clip. `run.py <name> build` runs the whole chain (slim to review sheet) in one go, skips stages that are up to date, refuses to overwrite hand edits without `--force`, and logs seconds per stage; `--out characters/<name>/work/trial` makes a trial build. Every stage checks `character.toml` first (`run.py <name> check-config`: unknown keys, types, missing files). Use it for every new character before writing per-character scripts.
- **Check a model:** `Blender -b --factory-startup -P scripts/check_character.py -- <model> --out <dir> [--face screen|none] [--layout FILE]` writes `report.json` and `contact_sheet.png`. Read both before and after every change. Its `learning_studio` block gives `standard_clips_missing`, `face_ok` (for a screen face: a `FaceScreen` material with UVs and a layout file) and `app_ready`.
- **Export for the web:** `scripts/optimize.sh [--plain] <in.glb> <out.glb> [texture-size]` (`--plain`: no meshopt compression, for a loader with no `MeshoptDecoder`) runs glTF Transform 4 optimize (meshopt, WebP) and validate. It merges identical materials, so check any material that code looks up by name. It runs with `--join false` so parts keep their own names, and `--prune-attributes false` so the `FaceScreen` keeps its UVs (the face texture is only added at runtime, so pruning would strip them).
- **Textures as files, for Learning Studio:** `python3 scripts/externalize_textures.py <in.glb> <out-dir> <name>` writes `<name>.glb` plus one `<name>-<role>.webp` per texture. A model with painted textures (Shard) must go to the app this way: three's loader reads an embedded image through `fetch()` on a `blob:` address, which the site's production `connect-src 'self'` blocks, so the model would load there with no textures. In the app each texture is imported in `avatarScene.ts` and listed in the character's `modelTextures`. A model with no textures (Orb) needs none of this.
- **Type-check Blender scripts:** `npx pyright` checks them against fake-bpy-module (Blender API stubs, version 20261211, in `.venv`, made with Homebrew Python 3.13 to match Blender's). It catches misspelled operators and attributes. Stubs only: `import bpy` still only runs inside Blender. Keep it at 0 errors and 0 warnings. Where the API returns a general type, use `typing.cast` to the specific type (`WireframeModifier`, `SunLight`, `ShaderNodeBackground`, `NodeSocketColor`); assign colours with slice assignment (`obj.color[:] = (...)`); node `inputs` are marked optional, so assert they are not None; `import numpy` takes a scoped `# pyright: ignore[reportMissingImports]` because Blender bundles numpy. Refresh with `.venv/bin/pip install -U fake-bpy-module` after a Blender upgrade.
- **Gesture library:** `scripts/gestures/` stores clips as data and brings in motion from other skeletons (Tripo motions, mocap). Stage 8's default is still the clip templates (`run.py <name> clips`); use the library to transfer a source animation onto a rig, or to record a tuned clip for reuse. Gestures are JSON files per body type in `scripts/gestures/library/<biped|quadruped>/` (turns per role about the character's axes, relative to the body type's reference pose in `bodies/`); a character's `characters/<name>/gestures.json` profile maps roles to its bones and clip names to gestures. Three commands, all `Blender -b --factory-startup [file] --python-exit-code 1 -P scripts/gestures/<script> -- ...`: `apply.py --profile FILE --out BLEND` (on the rig file) writes the clips; `extract_cli.py --profile FILE --action NAME --as GESTURE` records an existing action as a gesture; `transfer.py --source FILE --map MAP.json --body TYPE --as GESTURE` brings in motion from another skeleton. `preview.py` renders the strips. `extract_cli.py` and `transfer.py` refuse to replace a library gesture without `--force`. It needs a lean rig (no constraints, at most 60 bones, the limit `check_character.py` uses). Test with `tests/test_gestures.sh`; `tests/proof_gestures_roundtrip.sh` rebuilds Orb's and Shard's clips and compares them with the approved ones, and needs the main checkout's model files.
- **Start a character:** `scripts/new_character.sh [--imported] [--body biped_chibi|biped_stocky|biped_long_arm|quadruped] <name>` creates the folder layout below (`--imported` for the router's intake); `--body` also writes a starter `character.toml`.
- **Backup:** text files go to GitHub (`origin`, private `Xertox1234/tripo-models`; push after committing). Git ignores models, blends and images, so `scripts/backup.sh [--dry-run] [--delete]` mirrors `characters/` and `kb/` into iCloud Drive (`Backups/tripo-models`, or `$BACKUP_DIR`). Run it at the end of every stage that writes a model and before deleting anything; `LAST_BACKUP.txt` there has the time of the last run.
- **Drift check:** `python3 scripts/status_check.py [--root DIR] [--prs]` lists where a STATUS.md disagrees with the files (a stage marked todo whose output exists, a missing Current file, Stage: behind the files), work git would commit but hasn't, and branches not on main; `--prs` also asks GitHub whether a PR named in a STATUS.md header is already merged. Exit 1 on any drift. The session-start hook runs it (without `--prs`) and adds a `## Drift` section. A folder that is not a character (like `bakeoff`) gets a `REFERENCE.md` instead of a STATUS.md.

## Skills

Characters are made in a gated flow of 12 stages (see Pipeline). Each character's progress is in `characters/<name>/STATUS.md`: the stage, the next skill, what it is waiting for, and the current file. That file, not memory, decides what runs next.

Project skills in `.claude/skills/`:
- `using-workshop`: the router, loaded at every session start by `.claude/hooks/session-start.sh` (which also lists each character's stage). It reads STATUS.md and invokes the skill on its `Next:` line, and runs the intake for imported models.
- `character-brief` (stage 1): description, references and a short interview, giving an approved `concept/brief.md`; nothing is generated before it.
- `new-character` (stages 2 to 4): concept, four views, generate.
- `inspect-character` (stage 5): check script plus reading the report and contact sheet. Also usable alone, with no gates.
- `slim-mesh` (stage 6): reduce to the triangle budget.
- `rig-character` (stage 7), `animate-clips` (stage 8), `add-face` (stage 9).
- `export-character` (stages 10 to 12): export, optimize, check again, viewer, and the hand-over to Learning Studio.

Each stage skill has an Entry check (stop if an earlier stage is unfinished), a checklist, an approval stop where the person must say yes, and an Exit that updates STATUS.md. `tests/test_skills.sh` checks that shape.

Subagent in `.claude/agents/`: `model-reviewer`, a read-only second opinion on a character's report.json, contact sheets, three.js screenshot and STATUS.md. It returns PASS or FAIL with evidence. Stage 5 records its verdict (a raw generation is expected to fail; later stages fix it). Stage 6, stage 11 and any stage that reopens earlier work need its PASS.

## Layout per character

```
characters/<name>/
  concept/   brief.md, refs/ (the person's references), concept images and the chosen front view (mirrored to exact symmetry)
  views/     front, left, back, right turnaround for multiview generation
  gen/       raw generations, never edited (keep 2 to 4 variants)
  work/      .blend working files
  inspect/   check reports and contact sheets
  export/    web-ready GLBs
```

## Pipeline

| # | Stage | Skill | Ends with |
|---|---|---|---|
| 1 | Brief (interview) | character-brief | approved `concept/brief.md` |
| 2 | Concept | new-character | the person's pick of 4 concepts |
| 3 | Turnaround | new-character | approved four views |
| 4 | Generate (Meshy 7.5 N1, triangles, `polyCount` 25,000) | new-character | the person's pick of the variants, copied into `work/` |
| 5 | Check | inspect-character | report, contact sheet, the reviewer's verdict recorded |
| 6 | Clean up (Decimate for rigid parts, Quad Remesher for deforming parts) | slim-mesh | under budget, reviewer PASS |
| 7 | Rig | rig-character | `work/<name>_rig.blend`, parts parented or Auto-Rig Pro |
| 8 | Clips | animate-clips | the seven standard clips, approved |
| 9 | Face (screen face or none) | add-face | `FaceScreen` with UVs and `<name>.layout.json`, approved expressions |
| 10 | Export with optimize.sh | export-character | `export/<name>_web.glb` |
| 11 | Check again | export-character | `app_ready`, reviewer PASS |
| 12 | Viewer (`scripts/viewer`, the app's own tutor code) | export-character | screenshot, then the hand-over the person chooses |

An imported model (like Orb) goes through the router's intake: stages 1 to 4 are `skipped (imported)` and later stages are `done` only where the check proves it.

The viewer is `scripts/viewer/` (build with `bash scripts/viewer/build.sh`, test with `tests/test_viewer.sh`). It loads a GLB with Learning Studio's own face-screen and clip code, and writes a `#status` JSON (ready, face materials found, clips missing, `extensionsRequired`). Learning Studio's own loader has no `MeshoptDecoder`, so a meshopt-compressed GLB needs either that app change or an uncompressed copy; export-character asks.

The viewer can also be sized, put on a light page, and shown with the app's bloom (the glow that a character's emissive map spills past its outline; the module is Learning Studio's `tutorBloom.ts`). URL parameters, all optional: `w`, `h` (canvas size in CSS pixels, 420 and 560), `dpr` (pixel ratio), `framing=bust`, `bg=light`, `bloom=1` with `strength`, `radius` and `face` (defaults 0.07, 0.1 and 1, the approved faint level), `speak=1` (hold the speaking pulse at its peak), `resize=1` (make the glow on a canvas of another size, then resize, as the app does), `expression`, `clip` and `t` (hold a pose), and `measure=1`, which adds a `glow` block of numbers to the status (`viewer.ts` says what each is). The status's `bloom` is `"off"` (not asked for), `"on"`, or `"unavailable"` (asked for, but the app's checkout has no bloom module, or the GPU cannot do it). `build.sh` reads `LS_FRONTEND` (the app's frontend folder; point it at a Learning Studio worktree to test that branch's tutor code) and `LS_NODE_MODULES` (where three is, for a worktree with no `node_modules`). `tests/test_viewer.sh` also reads `MODELS_ROOT`, the checkout that has the model files, so it can run from a worktree; the app's checkout has the bloom module since PR 177, so a checkout without it fails the test; set `REQUIRE_BLOOM=0` to skip the bloom checks instead (prints `NOT TESTED`), for example against an older Learning Studio branch.

The full reasoning is in the research doc: https://claude.ai/artifact/SZhxbD98mFeFp6my3xnoqi

## Rules

- Never edit files in `gen/` or a character's original source. Copy them into `work/` first.
- Learning Studio's own files live elsewhere (`~/projects/learning_studio`, a git repo; Orb's art on `/Volumes/U34Bolt/learning_studio`). Back up before replacing anything there, and ask before committing.

## Sandbox

- **Editing skills:** the Bash sandbox blocks writes to `.claude/skills/` (and `.claude/hooks/`). Edit skill files with the Edit or Write tool, which asks for permission instead. Don't use shell commands like `sed` or `cat >`, and don't remove the protection.
- **Contact sheets:** Blender can't reach the GPU (Metal) inside the sandbox. `check_character.py` writes report.json and then crashes (exit 139) at the render, leaving the old contact_sheet.png in place. Run checks that render with the sandbox off, and check the sheet's timestamp before reading it.
- **Git:** this folder is a git repo (large `.blend`, `.glb` and image files are git-ignored). Commands that write to `.git` need the sandbox off. Commit only when asked.
