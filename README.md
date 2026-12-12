# Tripo models: character pipeline tools

Budgets, rules and the full pipeline are in `CLAUDE.md`. This file is the quick reference for the flow and the scripts.

## How a character gets made

Ask Claude Code to make, continue or export a character. The `using-workshop` skill (loaded at every
session start) reads `characters/<name>/STATUS.md` and runs the skill for the next stage. Each stage
checks that the earlier ones are finished, stops for your yes where a choice is yours, and updates
STATUS.md when it is done, so a new session picks up where the last one stopped.

| # | Stage | Skill | You approve |
|---|---|---|---|
| 1 | Brief | character-brief | the brief |
| 2 | Concept | new-character | 1 of 4 concepts |
| 3 | Turnaround | new-character | the four views |
| 4 | Generate | new-character | which variant to take forward |
| 5 | Check | inspect-character | (the model-reviewer's verdict is recorded; a raw generation is expected to fail) |
| 6 | Clean up | slim-mesh | deleting any strays (and the model-reviewer must PASS) |
| 7 | Rig | rig-character | |
| 8 | Clips | animate-clips | the clips |
| 9 | Face (screen face or none) | add-face | the expressions, for a screen face |
| 10 | Export | export-character | |
| 11 | Check again | export-character | (the model-reviewer must PASS) |
| 12 | Viewer | export-character | the hand-over: replace in Learning Studio (after a backup), stage on U34Bolt, or hold it |

A model made elsewhere (like Orb) goes through an intake instead of stages 1 to 4: its original is
copied into `source/`, and later stages count as done only where the check proves it.
Ask "where are we?" for one line per character. Checking a model (`inspect-character`) works on any
file, outside the flow.

## Start a character

```bash
scripts/new_character.sh [--imported] <name>
```

Creates `characters/<name>/` with the folders below, a `NOTES.md` to fill in and a `STATUS.md` at
stage 1. `--imported` (the intake) writes stages 1 to 4 as `skipped (imported)` and `Next: intake`.
Names are letters, digits, `-` and `_`.

## Check a model (report + contact sheet)

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
  -P scripts/check_character.py -- characters/<name>/export/<name>_web.glb --out characters/<name>/inspect/web
```

Accepts .glb, .gltf, .fbx or .blend. Writes:

- `report.json`: triangles per object, non-manifold edges, loose vertices, quads and n-gons, left/right
  symmetry score, size and placement, unapplied transforms, bones, bone influences, shape keys, clips,
  textures, stray objects, budget pass/fail, a `learning_studio` block (standard clips missing, whether
  the face material is there, `app_ready`) and a plain list of warnings.
- `contact_sheet.png`: front, back, left, top and three-quarter views. Top row in EEVEE with the real
  materials (key, fill and rim light), bottom row wireframe about one pixel wide.

Options:

| Option | Default | Meaning |
|---|---|---|
| `--max-tris` | 30000 | triangle budget |
| `--max-tex` | 1024 | largest texture side in px |
| `--hero` | off | raises the texture limit to 2048 (hero characters only) |
| `--max-bones` | 60 | bone budget |
| `--max-mb` | 1.0 | GLB size limit (glTF input only) |
| `--face` | `screen` | face type from NOTES.md: `screen` needs a `FaceScreen` material with UVs and a layout file; `none` skips the face check |
| `--layout` | `<model dir>/<model name>.layout.json`, then `<model dir>/<name>.layout.json` (`orb_web.glb` finds `orb.layout.json`) | the face layout JSON (`uvAspect`, eye position and size) the tutor draws the face with |
| `--res` | 512 | tile size of the contact sheet |
| `--no-render` | off | report only |

The tutor plays clips by exact name (`idle`, `wave`, `think`, `point`, `nod`, `happy_hop`,
`turn_point_up`) and draws the screen face on a material named `FaceScreen`
(`frontend/src/components/tutor/` in learning_studio). The check warns when either is missing.

The contact sheet needs the GPU (Metal). Inside the Claude Code sandbox Blender crashes at the render
step after writing report.json, so run renders outside the sandbox.

## Export for the web

```bash
scripts/optimize.sh [--plain] characters/<name>/work/<name>_reduced.glb characters/<name>/export/<name>_web.glb [texture-size]
```

Runs glTF Transform 4 `optimize` (meshopt geometry, WebP textures capped at 1,024 px, light simplify,
resampled clips, unused data pruned) with `--join false`, so every part keeps its own named node, and `--prune-attributes false`, so the
`FaceScreen` keeps the UVs the tutor's runtime face texture needs. It
still merges identical materials: check any material the app finds by name. Then runs `validate`.
Its simplify is mild; reduce heavy parts in Blender first (see the slim-mesh skill).
In three.js, register `MeshoptDecoder` on `GLTFLoader`. Learning Studio's own loader has none yet, so
the export-character skill asks whether to add it there or hand over an uncompressed copy
(`--plain`: the same optimize with no meshopt compression).

Run the check script on the exported file too, to confirm nothing broke.

## View a character in the tutor viewer

```bash
bash scripts/viewer/build.sh          # before each use: it bundles Learning Studio's tutor code
python3 -m http.server 8765           # from the repo root
# open http://localhost:8765/scripts/viewer/index.html?glb=/characters/<name>/export/<name>_web.glb&layout=/characters/<name>/export/<name>.layout.json
```

Uses Learning Studio's own three.js and tutor code (face screen, clips), with buttons for every
gesture and expression. Leave `layout` out for a character with no face; add `&framing=bust` for head
and shoulders. It writes a `#status` JSON (`ready`, `faceMaterials`, `missing` clips,
`extensionsRequired`) that `tests/test_viewer.sh` reads in headless Chrome.

## Tests

```bash
bash tests/run_all.sh   # every suite; the viewer and Blender tests need the sandbox off
```

## Type-check

```bash
npx pyright
```

Checks `scripts/` against fake-bpy-module in `.venv`. Keep it at 0 errors and 0 warnings.

## Layout

```
characters/<name>/
  STATUS.md  the flow's record: stage, next skill, what it waits for, current file
  NOTES.md   body type, face, clips, generator settings, decisions
  concept/   brief.md, refs/, concept options, chosen front view
  views/     front, left, back, right for multiview generation
  gen/       raw generations, never edited
  source/    an imported original, when the character was not generated here (Orb)
  work/      .blend files, reduced GLBs, build scripts
  inspect/   check reports and contact sheets, one folder per label (source, web, ...)
  export/    web-ready GLBs
scripts/     check_character.py, optimize.sh, new_character.sh, status_template.md, viewer/
```
