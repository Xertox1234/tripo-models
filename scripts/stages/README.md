# Shared stage library

One set of Blender scripts for stages 6 (slim), 7 (rig), 9 (face) and 10 (export), driven by
`characters/<name>/character.toml`. Per-character code is the config plus real one-offs (an
`extra` hook such as Shard's star). Clips (stage 8) are still per character: `work/make_clips.py`.

Proven 2026-12-13: Joe, Shard2 and Alto2 rebuilt from their `work/v1.glb` give the same meshes,
weights, bones, face and layout as their hand-written scripts (compare.py: 0.000 mm, weight
difference 0.0000 to 0.0001), stage by stage.

## Run

From the repo root, with the repo venv (needs Python 3.11+ for tomllib; the Mac /usr/bin/python3 is 3.9):

```
.venv/bin/python scripts/stages/run.py NAME slim                      # work/<file>_slim.blend + .glb, glow_mask.png
.venv/bin/python scripts/stages/run.py NAME rig                       # work/<file>_rig.blend (src: _slim.blend)
# stage 8: clips stay per character -> work/<file>_clips.blend
.venv/bin/python scripts/stages/run.py NAME face                      # work/<file>_face.blend + <file>.layout.json (src: _clips.blend)
.venv/bin/python scripts/stages/run.py NAME fit-export                # export/<file>_web_plain.glb at <= target_mb
.venv/bin/python scripts/stages/run.py NAME export --ratio 0.7        # one fixed ratio, work/<file>_reduced.glb
```

Options: `--out DIR` writes there instead of work/ (use it for trial runs, e.g. `work/lib_test`),
`--src BLEND` picks the input file. Blender is `$BLENDER` or `/Applications/Blender.app/Contents/MacOS/Blender`.
`NAME` is the folder under characters/ (`shard2`); `file` in the config names the outputs (`shard`).

Compare two builds: `Blender -b -P scripts/stages/compare.py -- A.blend B.blend PREFIX`
(objects, actions, vertex and triangle counts, max vertex distance, max weight and joint difference).

## character.toml

Top: `prefix` (object names `<Prefix>Body`, `<Prefix>Rig`), `file`, `body_type`.

- `[slim]` `source`, `height` (0 keeps the generated height), `mirror` (`-X`/`+X`: which side to keep),
  `sharp_deg`, `texture`, `face_check` (fraction of front-facing normals that must face -Y),
  `weld_relative` (scale the weld distance with height), `[slim.glow]`: one colour rule
  (`value_min`, `sat_min`, `sat_max`, `blue_over_red_max`, `red_over_mingb_max`, `red_ge_green`)
  or `any = [rule, ...]`, plus `strength`.
- `[rig]` `weights` = `heat` or `voxel` (+ `voxel_size`, default 0.006; use voxel for Meshy meshes
  that self-intersect), `bones` (`side = true` makes .L/.R with `{s}`; `chain = n` makes n bones from
  head to tail, named with `{i}`), `fix` rules: `fade` (groups, axis z/y/x/absx, range, keep
  below/above, `to`, optional `keep_if_z_above`) and `take` (group, z and absx ranges).
- `[face]` `centre` [x, z], `half` [w, h], `n` (superellipse power), `gap`, `eyes` [x, z, r], `notch`
  [z, half-width, depth] (optional), `layout` {eye_u, eye_v, eye_rv}, `weights` = `copy` (from the
  body, `drop` = ["ear_*"]) or `head` (rigid), `extra` = a script run with ctx, body, rig, face, X, Y, Z.
- `[export]` `target_mb` (default 0.98), `quantize_normal` (8), `ratio_min` (0.3).

Examples: characters/joe (biped, heat), shard2 (quadruped, voxel, tail chain, star extra), alto2 (biped bear, voxel, rigid face).
