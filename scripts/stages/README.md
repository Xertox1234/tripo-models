# Shared stage library

One set of Blender scripts for stages 6 (slim), 7 (rig), 8 (clips), 9 (face) and 10 (export), driven by
`characters/<name>/character.toml`. Per-character code is the config plus real one-offs (an
`extra` hook such as Shard's star). Clips come from body-type templates in `clip_templates/` (see below).

Proven 2026-12-13: Joe, Shard2 and Alto2 rebuilt from their `work/v1.glb` give the same meshes,
weights, bones, face and layout as their hand-written scripts (compare.py: 0.000 mm, weight
difference 0.0000 to 0.0001), stage by stage.

## Run

From the repo root, with the repo venv (needs Python 3.11+ for tomllib; the Mac /usr/bin/python3 is 3.9):

```
.venv/bin/python scripts/stages/run.py NAME slim                      # work/<file>_slim.blend + .glb, glow_mask.png
.venv/bin/python scripts/stages/run.py NAME rig                       # work/<file>_rig.blend (src: _slim.blend)
.venv/bin/python scripts/stages/run.py NAME clips                     # work/<file>_clips.blend + _clips_check.json (src: _rig.blend)
.venv/bin/python scripts/stages/run.py NAME clips --template biped_chibi --out work/try   # try another body type
.venv/bin/python scripts/stages/run.py NAME clips --check-only --src work/<file>_clips.blend   # check existing clips
.venv/bin/python scripts/stages/run.py NAME face                      # work/<file>_face.blend + <file>.layout.json (src: _clips.blend)
.venv/bin/python scripts/stages/run.py NAME fit-export                # export/<file>_web_plain.glb at <= target_mb
.venv/bin/python scripts/stages/run.py NAME export --ratio 0.7        # one fixed ratio, work/<file>_reduced.glb
.venv/bin/python scripts/stages/run.py NAME glow --src B --out DIR    # re-tint the emission map of a built blend (+ --tint, --mix, --strength)
```

## Build: every stage in one command

```
.venv/bin/python scripts/stages/run.py NAME build                         # slim -> rig -> clips -> face -> fit-export -> review
.venv/bin/python scripts/stages/run.py NAME build --out characters/NAME/work/trial   # trial build, character's files untouched
.venv/bin/python scripts/stages/run.py NAME build --from clips --to fit-export      # rebuild part of the chain
.venv/bin/python scripts/stages/run.py NAME check-config                  # just check character.toml
```

`build.py` skips a stage whose config sections, scripts and input are unchanged since its last build; a
stage that ran makes every later one run; `--from S` rebuilds S onwards. It never overwrites an output
it did not make, or one changed since (a hand edit in Blender), unless `--force`. It copies the face
layout into `export/`, and logs seconds per stage to `work/build_log.jsonl` (state in
`work/build_state.json`). `--out` must be inside the repo (the review page serves it). Joe builds from
`work/v1.glb` to the review sheet in about 1 minute, choosing ratio 0.650 and a 0.969 MB GLB, as shipped.

Every stage checks `character.toml` first (`config.py`): unknown keys (with a did-you-mean), wrong types
and enum values, missing files, and the keys the stage needs. Add a key to `SCHEMA` in `config.py` when a
stage script starts reading it. `scripts/new_character.sh --body biped_chibi|biped_stocky|biped_long_arm|quadruped NAME`
writes a starter config from `scripts/character_template.toml`.

 writes there instead of work/ (use it for trial runs, e.g. `work/lib_test`),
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
  or `any = [rule, ...]`, plus `strength`. Optional `tint = "#RRGGBB"` (the brief's glow colour) and
  `tint_mix` (0.85): Meshy paints glow pale, and with the app's ACES tone mapping a pale map at
  strength 1.8 reads cream, pink or grey-blue on screen, so the map is pushed to the tint's hue with
  its brightness pattern kept (`glowtint.py`). Without `tint` nothing changes. Judge glow colour on
  the review sheet (the app's renderer), not the check's contact sheet, which clips at 1.8.
- `[rig]` `weights` = `heat` or `voxel` (+ `voxel_size`, default 0.006; use voxel for Meshy meshes
  that self-intersect), `bones` (`side = true` makes .L/.R with `{s}`; `chain = n` makes n bones from
  head to tail, named with `{i}`), `fix` rules: `fade` (groups, axis z/y/x/absx, range, keep
  below/above, `to`, optional `keep_if_z_above`) and `take` (group, z and absx ranges).
  `template` = `biped` or `quadruped` places the bones from landmarks when there are no `bones`
  (see Rig templates below); `ears`, `tail` (biped), `tail_bones` (quadruped, 6), `[rig.adjust]`.
- `[face]` `centre` [x, z], `half` [w, h], `n` (superellipse power), `gap`, `eyes` [x, z, r], `notch`
  [z, half-width, depth] (optional), `layout` {eye_u, eye_v, eye_rv}, `weights` = `copy` (from the
  body, `drop` = ["ear_*"]) or `head` (rigid), `extra` = a script run with ctx, body, rig, face, X, Y, Z.
- `[export]` `target_mb` (default 0.98), `quantize_normal` (8), `ratio_min` (0.3).

Examples: characters/joe (biped, heat), shard2 (quadruped, voxel, tail chain, star extra), alto2 (biped bear, voxel, rigid face).

## Clips (stage 8)

`clips.py` builds the 7 standard clips plus the chosen extras from a template, writes one action per
clip on its own muted NLA track, and checks every clip (`<file>_clips_check.json`, warnings in the log):
start and end at rest (idle loops), arms clear the head (and forearms/hands the torso), hands not
hidden behind the head from the front, planted feet don't slide (bipeds 10 mm, quadrupeds 25 mm).

| Template | From | Head / arm (of height) | Extras |
|---|---|---|---|
| `biped_long_arm` | Joe | 0.235 / 0.513 | chest_tap, knuckle_lean, shrug |
| `biped_stocky` | Alto2 | 0.270 / 0.405 | sit_listen, cheer, stretch_yawn |
| `biped_chibi` | Orb2 | 0.389 / 0.338 | cheer, spin, no |
| `quadruped` | Shard2 | (Euler, IK paws) | tail_swirl, curl_rest, sit_listen, ear_flick |

Poses are world-axis turns and arm directions (bipeds) or bone-local Euler turns (quadruped), so a
template carries to any rig with the same bone names; arm rest directions and leg lengths come from
the rig, and root offsets scale with height. With no `template` in the config, the nearest biped
template by proportions is used; the log always names the nearest. A template may name optional
bones (Alto's ears); a rig without them skips those keys.

Config `[clips]`: `template`, `extras` (list), `tempo` (>1 slower), `amplitude` (scales turns),
`bounce` (scales vertical root motion), `extra` (a script with P, clips, X, Y, Z for one-off clips).

Proven 2026-12-13: Joe, Alto2, Orb2 and Shard2 rebuilt from their rigs match their hand-written
`make_clips.py` clips exactly (`compare_clips.py`: 0.0000 deg, 0.000 mm on every frame of all 41
clips), and every approved clip passes the checks. Cross-test: Orb with `biped_stocky` or
`biped_long_arm` warns on wave/cheer (arm through the helmet) and turn_point_up (hand hidden
behind the helmet), the problems the old Orb really had.

Compare clips: `Blender -b -P scripts/stages/compare_clips.py -- A.blend B.blend PREFIX`.

## Rig templates (stage 7)

`scripts/stages/rig_templates.py` voxelises the slim body (128 cells over the height, closed by a
voxel remesh), slices it, and finds landmarks from the parts in each slice: crotch (legs merge), leg
line and toe, armpit (arms merge), arm centre line and hand tip, neck and head start (the torso
narrows), ears (two parts on top), tail (rearmost point, or the long part behind the hips for a
quadruped). `biped()` and `quadruped()` turn them into the usual bone list with our bone names, so
clip templates, weight fixes and the app work unchanged.

```
[rig]
template = "biped"        # or "quadruped"; used when there are no [[rig.bones]], or with --template
ears = true               # biped extras (default false); quadruped: ears default true, tail_bones = 6
tail = true
[rig.adjust]              # optional offsets after placement (.L side or centre bone; .R mirrors)
"hand.L" = { tail = [0, 0, 0.03] }
```

`run.py NAME rig` writes `work/<file>_template_bones.toml` whenever a template is set: paste it into
character.toml to freeze and hand-tune the rig. With both bones and a template the log prints how far
each template joint is from the config's. `run.py NAME rig --template biped --out DIR` builds a rig
from the template even when bones exist (to try it).

Proven 2026-12-14 (kb/tests/2026-12-14_rig_templates): on Joe, Alto2, Orb2 and Shard2 the template
joints land a mean 2.0-3.7% of height from the hand-placed ones (max 7.8%, Joe's hand tip), and the
rigs built from the templates pass every clip check (41 of 41 clips) with the same clips. The shipped
rigs (explicit bones) are unchanged: compare.py gives 0.000 mm. Test: tests/test_rig_templates.sh.

## Review sheet

`.venv/bin/python scripts/stages/run.py NAME review` writes `characters/NAME/inspect/review_sheet.png`: the
plain web GLB drawn with the app's own tutor code (room, rim lights, face screen, `tutorBloom`) in
headless Chrome. One image to approve clips, face and glow together:
- bloom at `[review] strengths` (default 0, 0.4, 0.8; radius 0.4, face 0.5) on the app's dark and light page;
- every expression in `faces.ts`, bust view;
- every clip at 6 moments, full view.

`[review] app` is the app's character key (robot = Alto, shard, joe, orb): its camera views are used;
leave it out for a character not in the app yet (views framed from the model's height).
The tutor code comes from `LS_FRONTEND` (default `~/projects/learning_studio-review/frontend`, a detached
worktree of learning_studio origin/main with main's node_modules symlinked). Runs in about 20 s.
Remote sessions get blocked by auto mode on headless Chrome: Will runs it in Terminal.
