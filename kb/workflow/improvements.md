---
name: Workflow improvements backlog
description: Ranked ways to make the 12-stage character workflow faster, cheaper and more reliable
---
# Workflow improvements (review of Joe, Shard2, Alto2; 2026-12-13)

Evidence: characters/{joe,shard2,alto2}/NOTES.md and STATUS.md, their work/ scripts, kb/log/runs.jsonl. All three reached stage 12 in one day each, so the flow works; the cost is in copying and re-tuning. Tags: [T] seen in our files, [I] proposal.

## What repeats today [T]
- Each character has its own make_slim/make_rig/make_clips/make_face/make_export scripts, ~2,500 lines in total across the three, copied from the previous character and edited. make_export.py is the same 49 lines in all three except names and the ratio.
- Heat weighting failed on Meshy meshes twice (Shard2's ruff, Alto2's body); both copied the same 6 mm voxel-proxy + Data Transfer block.
- Export size is found by trial: 0.7 -> 0.65 (Joe), 0.7 (Shard2), 0.7 gave 1.047 MB so 0.62 (Alto2). Every result lands at 0.97-0.99 MB.
- Emission mask by colour threshold (Joe value>0.62 sat<0.35; Alto2 amber pixels) and mirroring -X when mirror error is small (Joe 6.1%, Alto2 0.29%) are hand-coded each time.
- "Check bloom in the app" is left open on all three.
- Approvals arrive in pieces (Alto2 waits on clips and face separately).
- Shard2 rounds are in PROMPTS.md only; Alto2 logs to runs.jsonl (the new rule works when the skill is followed).

## Status
- 2026-12-13: items 1 and 2 done (Will chose the shared library). `scripts/stages/` + `characters/{joe,shard2,alto2}/character.toml`; all three rebuild to their shipped blends exactly at every stage [T]. fit-export picks 0.650 / 0.694 / 0.584 for Joe / Shard2 / Alto2 (0.969 / 0.972 / 0.970 MB) in ~40 s [T]. Clips (stage 8) and rig templates by body type (item 3) are next.
- 2026-12-13: item 3, clip half, done: `run.py NAME clips` from body-type templates with automatic checks; all 41 shipped clips reproduced exactly (kb/rigging/clip-templates.md). Rig templates (landmark-placed bones) are still open.
- 2026-12-14: item 4 built: `run.py NAME review` -> inspect/review_sheet.png (bloom strengths on dark/light page, all 22 faces, all clips) with the app's tutor code in headless Chrome; first sheet Shard2 in 17 s. No character has bloom switched on in the app yet; the sheet is where to pick strengths.
- 2026-12-14: glow strengths picked from the sheets (learning_studio PR 177); skill tune-ups (item 5, 6) committed 4a1ef62.
- 2026-12-14: mesh overlap check added (`scripts/mesh_overlap.py`, wired into check_character): crossing and hidden faces per mesh. All shipped tutors pass clean (kb/tests/2026-12-14_overlap). Rig templates (item 3, rig half) next.
- 2026-12-14: item 3, rig half, done: `[rig] template = "biped" | "quadruped"` places bones from voxel landmarks; mean 2.0-3.7% of height from the hand-placed rigs, all 41 clips pass on template rigs (kb/tests/2026-12-14_rig_templates). Every ranked item is now built.

## Ranked improvements [I]
1. **Shared stage library + one config per character.** `scripts/stages/` with `slim.py`, `rig.py` (voxel-proxy weights built in), `face.py`, `export.py`, driven by `characters/<name>/character.toml` (height, mirror, emission rule, rig template, clip template, face ellipse, export target). Per-character code shrinks to the config plus real one-offs. Biggest saving: new characters become config, and a fix lands once for all.
2. **Auto-fit export to 1 MB.** export.py searches the decimate ratio (bisection on the measured GLB size, target 0.95 MB) instead of trial runs. Small, safe, saves a Blender round trip per character.
3. **Rig and clip templates by body type.** biped-gorilla (Joe), quadruped (Shard), biped-bear (Alto) become templates with landmark probing (Shard2's probe_landmarks.py) to place joints; clips retarget by bone names. A new character of a known type then needs only landmarks.
4. **One review sheet per approval.** A single page (or image) with the clip strip, face expressions and a bloom-on viewer shot, so Will approves clips + face + glow in one go. Add a headless three.js bloom screenshot to stage 11 to close "check bloom" automatically.
5. **Front-load quality at generation.** Make blank-visor views (NB3 edits) and imageEnhancement false the default in new-character (Alto2 did both); for quadrupeds, log the Meshy head-shrink and offer the head-scale fix before stage 6.
6. **Stage timing and cost in STATUS.md.** Add start/end time and spend per stage, so we can see where time goes next round.
7. **Backfill the prompt log** (Shard2 rounds into runs.jsonl) so `kb.py lessons` covers every character.

Order of work suggested: 2 (an hour), then 1 with 3 as its rig part, then 4. 5 to 7 are small skill and template edits.
Don't change characters/alto2 while its PR is open; build the library on copies and prove it by regenerating Joe's export byte-for-byte close.
