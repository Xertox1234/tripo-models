---
name: slim-mesh
description: Stage 6 of the workshop flow, clean-up. Reduce a character's mesh to the Learning Studio triangle budget (Decimate for rigid parts, Quad Remesher for parts that bend) and keep its shading, before it is rigged. Use when STATUS.md's Next is slim-mesh, or when a model is over budget, too heavy or too slow.
---

# Slim the mesh (stage 6, clean-up)

Read `CLAUDE.md` for the budgets and rules. Never change the file in `gen/` or `source/`: work on a copy in `characters/<name>/work/`. This stage only reduces and tidies the mesh. Rigging, clips, the face and the web export come in later stages.

## Shared library first

For a generated character, run this stage with the shared library instead of writing a `work/make_slim.py`: `.venv/bin/python scripts/stages/run.py <name> slim`. It reads `characters/<name>/character.toml` (see `scripts/stages/README.md`; copy the closest of characters/joe, shard2 or alto2 and edit it). It imports `[slim] source`, scales to `height`, stands it on the floor facing -Y, welds, mirrors the better side, marks sharp edges, builds the glow mask from the colour rule and saves `work/<file>_slim.blend` and `.glb`. Read its printed mirror error and glow share; open `work/glow_mask.png`. Tune the config and re-run; add a one-off only as an `extra` hook (face) or a `fix` rule (rig). Write by hand only what the library can't do, and note why in NOTES.md. Trial runs go to `--out characters/<name>/work/lib_test`; compare builds with `scripts/stages/compare.py`. The checks, review and approvals below still apply.

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row (1 to 5) is `todo` or `doing`, stop and invoke that stage's skill instead.
2. Set row 6 to `doing` and `Stage: 6 clean up`. Announce: "Stage 6, clean up: using slim-mesh."
3. The model to reduce is the one on the `Current file:` line. If that file doesn't exist, say so before going on. If `Waiting for:` names an approval, ask for it before anything else.

## Checklist

Track these as todos.

### 1. Measure

Read the stage 5 report (`inspect/source` for an imported model, `inspect/gen_v<n>` or `inspect/work` for a generated one); run `inspect-character` on the current file if there is none. Note total triangles, the objects carrying most of them, any strays, and the materials the app looks up by name (`FaceScreen` above all). The body type and face come from NOTES.md.

### 2. Sort the parts

Open the work copy in Blender (Blender MCP). Save it as `work/<name>_slim.blend` before changing anything. For each mesh:
- **Rigid:** a part that never bends, such as a robot's shell, plates and limbs (in a rigged import, parented to a bone with no vertex weights). A rigid robot is almost all rigid parts.
- **Deforming:** a part that will bend at joints in a bending body (in a rigged import, it has an armature modifier with weights).
- **Stray:** unparented, no material, often off to the side (Orb had a 2 m Icosphere). **Approval stop:** set `Waiting for: OK to delete <stray names>`, show where the strays are, and ask with AskUserQuestion before deleting them from the work copy. This is the only approval in this stage; skip it when there are no strays.

### 3. Reduce

- **Rigid parts: Decimate (collapse).** Start with the biggest object. Keep the original hidden in the .blend (`<part>_original`) so you can compare. Around 0.15 held up on Orb; 0.09 looked crumpled and wavy.
- **Deforming parts: Quad Remesher**, so joints get clean edge loops. Set `adapt_quad_count` False and give a target count, or it ignores the target. Output comes back unparented with the wrong transform: set `qr.matrix_world = src.matrix_world` and re-parent it. If the part already has weights, transfer them from the original.
- **Not Quad Remesher on layered or rigid shells:** on Orb's helmet it broke shading where the glass and shell layers overlap.
- **Keep smooth shading:** after decimating a curved part, add a Data Transfer modifier (face corner data, custom normals, nearest face interpolated) from the hidden full-res copy, so low-poly curves shade like the original. Then bake it in (apply the modifiers): a live Data Transfer makes the glTF exporter re-evaluate it every animation frame, which takes minutes. Orb's `characters/orb/work/rebuild_v2.py` does both.
- **Spend triangles where people look:** keep them on the biggest curved surface (the head) and take them from small parts.
- **Tripo can also reduce a model, for credits.** Blender is the default here because it is free and keeps part names. The Tripo Studio MCP (server `tripo`) has two tools; read their schemas first, and ask the person before spending credits:
  - `tripo_remesh_model`: 500 to 50,000 faces, triangles or quads, only for a whole model with no texture, parts or rig (estimate: 5 credits for triangles, 10 for quads).
  - `tripo_smart_low_poly_model`: triangles 500 to 20,000 or quads 500 to 10,000, can bake the texture (`do_bake`), and needs `part_names` from `tripo_get_model_asset` (estimate: 30 credits).
  - Both work on a model in the Tripo account, not on a local file. Export the result, save it in `work/`, and run the same check on it.
- Keep part names and the materials the app looks up by name. Note in NOTES.md if a build script can regenerate the model and overwrite this work (Orb's `build_orb.py` did).

### 4. Check

Run the check from `inspect-character` on `work/<name>_slim.blend` (label `slim`) after each pass, with `--face` from NOTES.md. Stop once under 30,000 triangles with some margin. Read the report and the contact sheet, and compare with the stage 5 report: same parts, no holes or crumpling, symmetry close to the source's (decimation lowers it a little; Orb went 0.918 to 0.914). Save a side-by-side render of any heavily reduced part to `work/`.

### 5. Review

Ask the `model-reviewer` subagent to review `inspect/slim` against the stage 5 report. Tell it this is the clean-up stage: judge triangles, textures, shape, shading, symmetry and strays; missing clips, rig and face are expected here and belong to later stages. Fix the blocking issues and re-check until it returns PASS. The stage needs its PASS; if the person accepts a FAIL item instead, record their reason in the row.

## Exit

Update STATUS.md:
- row 6: `done`, note the triangle count and the reviewer verdict (for example `26,510 tris, reviewer PASS`);
- `Stage: 7 rig`, `Next: rig-character`, `Waiting for: nothing`;
- `Current file: work/<name>_slim.blend`.

Tell the person in one line the before and after triangle counts and that rigging comes next, then invoke `rig-character`.
