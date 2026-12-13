# Tripo models: character workshop

This folder is where 3D characters for the Learning Studio tutor are made. They are made here, then exported as web-ready GLBs. Blender 5.3 is the core tool.

## Targets for every character

- **Size budget:** under 30,000 triangles, textures at most 1,024 px (2,048 only for a hero), under 60 bones, and a GLB under 1 MB after `scripts/optimize.sh`.
- **Standard clip names:** `idle`, `wave`, `think`, `point`, `nod`, `happy_hop`, `turn_point_up`. These are the names the tutor's state machine uses (`frontend/src/components/tutor/avatarMachine.ts` in learning_studio). Extra clips are fine.
- **Pose and placement:** stand on z = 0, centred on the origin, facing -Y in Blender (glTF +Z forward).
- **Rigid parts:** a robot's parts are parented to bones, with no skin weights. Reduce such parts with Decimate, not Quad Remesher; they never bend.

## Tools

- **Blender:** `/Applications/Blender.app/Contents/MacOS/Blender` (not on PATH).
- **Add-ons:** Auto-Rig Pro 3.79 (rigging, Remap retargeting), Quad Remesher 1.4 (licensed, for deforming parts), Tripo Bridge 1.1 (sends models from Tripo Studio in Chrome).
- **Blender MCP (Blender Lab):** runs code in the open Blender. After `read_homefile`, importers need `bpy.context.temp_override(window=..., area=..., scene=..., view_layer=...)`.
- **Quad Remesher quirk:** output comes back unparented with the wrong transform. Copy `matrix_world` from the source object.
- **Generation:** 3D models come from Tripo through the Tripo Studio MCP (server `tripo`, signed in to the Studio account; it spends the Pro plan's credits), or from Tripo Studio by hand. The Runware MCP is for the concept and view images. Its other 3D models (Rodin Gen-2, Hunyuan 3D, Meshy, TRELLIS.2) are alternatives only, when Tripo's result is not good enough; don't call Tripo through Runware, which bills the Runware balance for what the Pro credits cover.

## Scripts

- **Check a model:** `Blender -b --factory-startup -P scripts/check_character.py -- <model> --out <dir> [--face screen|none] [--layout FILE]` writes `report.json` and `contact_sheet.png`. Read both before and after every change. Its `learning_studio` block gives `standard_clips_missing`, `face_ok` (for a screen face: a `FaceScreen` material with UVs and a layout file) and `app_ready`.
- **Export for the web:** `scripts/optimize.sh [--plain] <in.glb> <out.glb> [texture-size]` (`--plain`: no meshopt compression, for a loader with no `MeshoptDecoder`) runs glTF Transform 4 optimize (meshopt, WebP) and validate. It merges identical materials, so check any material that code looks up by name. It runs with `--join false` so parts keep their own names, and `--prune-attributes false` so the `FaceScreen` keeps its UVs (the face texture is only added at runtime, so pruning would strip them).
- **Type-check Blender scripts:** `npx pyright` checks them against fake-bpy-module (Blender API stubs, version 20261211, in `.venv`, made with Homebrew Python 3.13 to match Blender's). It catches misspelled operators and attributes. Stubs only: `import bpy` still only runs inside Blender. Keep it at 0 errors and 0 warnings. Where the API returns a general type, use `typing.cast` to the specific type (`WireframeModifier`, `SunLight`, `ShaderNodeBackground`, `NodeSocketColor`); assign colours with slice assignment (`obj.color[:] = (...)`); node `inputs` are marked optional, so assert they are not None; `import numpy` takes a scoped `# pyright: ignore[reportMissingImports]` because Blender bundles numpy. Refresh with `.venv/bin/pip install -U fake-bpy-module` after a Blender upgrade.
- **Gesture library:** `scripts/gestures/` makes a character's clips from data. Gestures are JSON files per body type in `scripts/gestures/library/<biped|quadruped>/` (turns per role about the character's axes, relative to the body type's reference pose in `bodies/`); a character's `characters/<name>/gestures.json` profile maps roles to its bones and clip names to gestures. Three commands, all `Blender -b --factory-startup [file] --python-exit-code 1 -P scripts/gestures/<script> -- ...`: `apply.py --profile FILE --out BLEND` (on the rig file) writes the clips; `extract_cli.py --profile FILE --action NAME --as GESTURE` records an existing action as a gesture; `transfer.py --source FILE --map MAP.json --body TYPE --as GESTURE` brings in motion from another skeleton. `preview.py` renders the strips. `extract_cli.py` and `transfer.py` refuse to replace a library gesture without `--force`. It needs a lean rig (no constraints, at most 60 bones, the limit `check_character.py` uses). Test with `tests/test_gestures.sh`; `tests/proof_gestures_roundtrip.sh` rebuilds Orb's and Shard's clips and compares them with the approved ones, and needs the main checkout's model files.
- **Start a character:** `scripts/new_character.sh [--imported] <name>` creates the folder layout below (`--imported` for the router's intake).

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
| 4 | Generate (quads, face limit 8k to 20k) | new-character | the person's pick of the variants, copied into `work/` |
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

The full reasoning is in the research doc: https://claude.ai/artifact/SZhxbD98mFeFp6my3xnoqi

## Rules

- Never edit files in `gen/` or a character's original source. Copy them into `work/` first.
- Learning Studio's own files live elsewhere (`~/projects/learning_studio`, a git repo; Orb's art on `/Volumes/U34Bolt/learning_studio`). Back up before replacing anything there, and ask before committing.

## Sandbox

- **Editing skills:** the Bash sandbox blocks writes to `.claude/skills/` (and `.claude/hooks/`). Edit skill files with the Edit or Write tool, which asks for permission instead. Don't use shell commands like `sed` or `cat >`, and don't remove the protection.
- **Contact sheets:** Blender can't reach the GPU (Metal) inside the sandbox. `check_character.py` writes report.json and then crashes (exit 139) at the render, leaving the old contact_sheet.png in place. Run checks that render with the sandbox off, and check the sheet's timestamp before reading it.
- **Git:** this folder is a git repo (large `.blend`, `.glb` and image files are git-ignored). Commands that write to `.git` need the sandbox off. Commit only when asked.
