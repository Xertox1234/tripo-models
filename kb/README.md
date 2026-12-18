# Character knowledge base

What we know about making sellable 3D characters with this workshop's fixed toolset: **Nano Banana 3** (images, `google:gemini-nano-banana@3` on Runware) and **Meshy 7.5** (3D, `meshy:meshy@7.5`, `meshy-n1` texture). Written for Claude agents first, people second. Started 2026-12-13.

## How to use it (agents)

1. Before any generation, read the topic notes for that model (below) and run `python3 kb/kb.py search <words>` for the job at hand ("turnaround quadruped", "blank visor", "a-pose").
2. Start a prompt from the best earlier run, not from scratch: `python3 kb/kb.py runs --purpose concept_sheet_4view --verdict picked`, then `python3 kb/kb.py show <id>` prints its settings, references and the full prompt.
3. Make the call with `python3 scripts/gen/runware.py run JOB.json`: it logs the run with its real cost, and you set the verdict after with `kb.py verdict`. For a run made another way, write the run as JSON and `python3 kb/kb.py log run.json`. One object per result (see "Run format"). Put lessons that hold beyond one character in the topic note too.
4. When a source or test changes what we believe, edit the note and its evidence tag; don't append a contradiction.

`kb.sqlite` is an index built automatically from the text files on every command; it is gitignored. Never edit it. If FTS5 is missing in a Python build, search falls back to plain LIKE.

## Evidence tags

Every claim carries one:
- **[V]** verified in an official source (Google, DeepMind, Runware docs or the live Runware schema), linked in `sources.md`.
- **[T]** tested by us; the run id follows (for example `[T kbtest.2026-12-13.A_parts]`).
- **[C]** community or press source, not checked against an official one.
- **[I]** inferred: our reasoning, not yet tested. Test it before relying on it.

## Map

| File | Read it when |
|---|---|
| `nb3/model.md` | You need NB3's facts: Runware fields, sizes, prices, limits, response shape. |
| `nb3/prompting.md` | You are writing any NB3 prompt. Official rules plus our lessons. |
| `nb3/layers.md` | Splitting an image into parts, blank visors, part sheets; how layers fit the pipeline. |
| `nb3/other-features.md` | Transparency, masks, SVG, upscale, normals/depth, search grounding. |
| `nb3/recipes.md` | Copy-paste request templates that worked. |
| `meshy/model.md` | Meshy 7.5 facts: Runware fields, exclusive options, prices, outputs. |
| `meshy/guide.md` | Getting good characters from Meshy: inputs, texture model, pose, drift, blank visor. |
| `meshy/recipes.md` | Meshy request templates that worked. |
| `blender/cleanup.md` | Cleaning a Meshy GLB in Blender (scale, facing, slimming, materials, glow). |
| `rigging/rig-and-clips.md` | Rigging (rigid vs weighted), the tutor clip contract, animation lessons. |
- `rigging/clip-templates.md`: research and design for clip templates by body type (stage 8).
| `export/web-and-app.md` | Export to a small web GLB and getting it into Learning Studio. |
| `qa/checks.md` | What to check before calling a character done (check script, reviewer, budgets). |
| `blender/addons.md` | What is installed in Blender 5.3, what each add-on is for, and what to buy next (prices). |
| `blender/addon-guide.md` | Before using any add-on: can a script drive it, the recipe, what survives glTF, how to learn a new one (incl. YouTube tutorials). |
| `blender/bradley-node-presets.md` | Using Bradley Node Presets (CC0 geometry/shader presets): demo file, tooltips, tutorial index, and how his interactive shield VFX is built. |
| `blender/asset-libraries.md` | Poly Haven, ambientCG and Cartesian Caramel remote libraries: contents, sizes, CC0, where they help (HDRIs for renders, robot surface materials). |
| `game/standards.md` | Making a character game-ready: topology, retopo, UVs, PBR, baking, LODs, budgets per platform. |
| `game/engines-and-rigs.md` | Export to Unreal, Unity, Godot; humanoid skeleton rules (Epic, Unity, Mixamo); ARKit 52 and visemes. |
| `game/deliverables.md` | What buyers and Fab expect in a game character pack; listing facts; pre-sale checklist. |
| `workflow/improvements.md` | Ranked backlog of improvements to the 12-stage workflow, from the Joe/Shard2/Alto2 runs. |
| `tools/sculta.md` | Considering Sculta (pure-Rust headless modeller / MCP for agents): scope, what a GLB round trip drops, where it could fit. |
| `tripo/fallback.md` | Short note on Tripo, only if Meshy is unavailable. |
| `tools_render_ortho.py` | Headless ortho renders of a GLB (front/left/back/right) without the Mac's Blender. |
| `research/orb2-vs-family.md` | Why Orb2 is our best character so far, and the prompt/ref/settings recipe to copy. |
- `research/nb3-prompt-ab.md`: A/B test of the NB3 sheet prompt (render ref wins, 4K and guides don't help).
| `research/papers.md` | Papers behind the methods (layer decomposition, perception, multi-view to 3D). |
| `market/demand.md` | Deciding what kind of character to make for sale. |
| `market/popular-assets.md` | What game assets sell now, buyer complaints, competition, and ranked product ideas for us. |
| `market/mascot-chatbots.md` | Will's focus: mascot chatbots. Buyers, competitors, prices, package, reuse of tutor code, first offers. |
| `market/licensing.md` | Selling: AI disclosure rules, who owns outputs, copyright. |
| `market/product-pipeline.md` | The plan for turning the tutor pipeline into sellable products. |
| `sources.md` | Every link, with the date read and what it supports. |
| `log/runs.jsonl`, `log/templates.jsonl` | The prompt log (all generations since the gorilla). |
| `tests/` | Small experiments with their images and RESULTS.md. |

Order of a character: `nb3/` (concept and views) -> `meshy/` (3D) -> `blender/` -> `rigging/` -> `export/` -> `qa/`. For game assets add `game/` after `meshy/` (it changes the Blender, rigging and export steps). The toolchain notes (blender, rigging, export, qa) were mined from CLAUDE.md, the skills, Joe's and Shard2's NOTES/STATUS, the bake-off RESULTS and learning_studio PRs #164 and #169.

## Run format (`log/runs.jsonl`)

Required: `id` (`<character>.r<round>.<name>`), `date`, `character`, `purpose`, `model`. Usual: `round`, `settings` (exact request fields), `refs` (list of `{n, uuid, role}` in request order), `prompt` (word for word) or `template` + `vars`, `system_template` or `systemPrompt`, `task`, `image`, `outputs`, `cost`, `file`, `label`, `verdict` (picked, good, mixed, rejected, failed, lesson, pending), `result` (what it got right and wrong), `tags`, `source`.
A round's lessons are a run with `purpose: lessons`, `verdict: lesson`. Purposes: concept_sheet_3view, concept_sheet_4view, concept, view_split, view_from_ref, edit_add_part, edit, layers, transparent, sprites, perception, upscale, svg, 3d, lessons, test.

Per-character `characters/<name>/PROMPTS.md` files stay as the readable story of each character (why choices were made); the runs here are the structured, searchable copy. Joe and Shard2 (rounds 1 to 7) were imported on 2026-12-13.

## Useful queries

```
python3 kb/kb.py lessons                      # every lesson so far
python3 kb/kb.py runs --verdict picked        # what got chosen
python3 kb/kb.py stats                        # spend per character and model
python3 kb/kb.py sql "select id, json_extract(settings,'$.thinkingLevel') t, verdict from runs where model like '%banana%'"
```
