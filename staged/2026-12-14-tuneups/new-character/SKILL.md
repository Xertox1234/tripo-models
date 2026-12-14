---
name: new-character
description: Stages 2 to 4 of the workshop flow, from an approved brief to a raw generated mesh: concept, four views, generate. Use when STATUS.md's Next is new-character, or when asked to make, design or generate a new character, mascot or avatar model (start with the router, which runs character-brief first); not for fixing or exporting an existing one.
---

# New character: concept to raw mesh (stages 2 to 4)

Read `CLAUDE.md` first for the budgets, clip names, layout and rules. This skill only orders the steps; it does not repeat them. It has three parts, each with its own approval stop and its own exit: **concept** (stage 2), **views** (stage 3) and **generate** (stage 4).

## Entry check

1. Read `characters/<name>/STATUS.md`. If an earlier row is `todo` or `doing` (row 1, the brief, for any part; rows 2 and 3 for the later parts), stop and invoke that stage's skill instead. Nothing is generated until `concept/brief.md` says `Status: approved`.
2. The `Next:` line picks the part: `new-character (concept)`, `new-character (views)` or `new-character (generate)`. If `Next:` names a different skill, invoke that one instead.
3. Set that part's row (2, 3 or 4) to `doing`, and set `Stage:`. Announce it, for example "Stage 3, turnaround: using new-character."
4. If `Waiting for:` names an approval, show the person what it is about again and ask for it before anything else.
5. Read `kb/README.md` and the notes for the model you will call (`kb/nb3/prompting.md`, `kb/nb3/recipes.md`, and `kb/nb3/layers.md` for splits), run `python3 kb/kb.py lessons` and `python3 kb/kb.py search <the job>`, then read `characters/<name>/PROMPTS.md` (create it if missing, see below). Start from the best logged prompt (`kb.py runs --verdict picked`, `kb.py show <id>`) and the lessons, not from scratch.

## Default models (decided 2026-12-13)

- **Images (concepts, sheets, views): Nano Banana 3** on Runware, `google:gemini-nano-banana@3`.
- **3D: Meshy 7.5** on Runware, `meshy:meshy@7.5`, with the `meshy-n1` texture and 3 or 4 views. It beat Tripo v3.1, Tripo H3.5, Rodin Gen-2, TRELLIS.2 and SAM 3D on Alto (`characters/bakeoff/`) and on the gorilla (`characters/gorilla/PROMPTS.md`, round 2).
- Tripo (Tripo Studio MCP) is the fallback: see "Fallback: Tripo" at the end. Use another model only when the person chooses it.

Model names, parameters and prompt wording change. Before each call, use the Runware skills and MCP instead of anything remembered:
- `list_models` to confirm the model still exists, and `runware-models` if a newer one may suit better (say so; don't switch without the person).
- `model_schema` before the first `run` with a model in a session; build the request from the schema. `runware-run` for how to call.
- `runware-prompting`, the model's own Runware guides (`model_details` lists them: prompting, subject consistency, multi-reference composition, text and layouts) and `character-consistency` for the wording.

Runware calls that matter here:
- `run` times out after 60 seconds even when the job goes on. Always pass your own `taskUUID` and `deliveryMethod: "async"`, then poll `get_task_details` with that UUID. Never resubmit a call whose outcome is unknown; poll it first.
- Reference images can be earlier Runware image UUIDs (no upload). Meshy refuses images uploaded from this Mac with `media_storage`, so every image Meshy gets must be made on Runware.
- `im.runware.ai` is blocked from sandboxes; download results with `curl` on the Mac.

## Prompts log (every stage)

Every generation is logged, so prompts get better over time. Two places, each with its own job:
- **`kb/log/runs.jsonl`, the structured log.** After each result, write one JSON object per result and run `python3 kb/kb.py log run.json` (it checks the fields and refuses duplicates). Fields: `id` (`<name>.r<round>.<label>`), `date`, `character`, `round`, `purpose` (concept_sheet_4view, view_split, edit_add_part, layers, 3d, ...), `model`, `settings` (the exact request fields), `refs` (`{n, uuid, role}` in request order), `prompt` word for word, or `template` + `vars` when a shared prompt is reused (add it once with `kb.py add-template`), `system_template` or `systemPrompt`, `task`, `image`, `outputs` (layer UUIDs), `cost`, `file`, `verdict` (picked, good, mixed, rejected, failed, pending), `result` (what it got right and wrong), `tags`. A round's lessons go in as one run with `purpose: lessons`, `verdict: lesson`. When the person picks a result, update its verdict to `picked` (edit that line).
- **`characters/<name>/PROMPTS.md`, the story.** Research read for this character (with links and dates), then per round: why the round was run, which lessons it applied, a short summary of the results and the person's choices, and the run ids. No need to repeat full prompts there; `kb.py show <id>` prints them.
- **Lessons that hold for more than one character** also go into the matching `kb/` note (for NB3, `kb/nb3/prompting.md` or `layers.md`), with an evidence tag `[T <run id>]`. Change the note rather than adding a contradiction.
- Refresh research when a model or guide changes: update `kb/nb3/` and `kb/sources.md`, not only this character's log.

## Checklist

Track the steps of the current part as todos. Every later step reads the brief, and NOTES.md records decisions and the reasons for them.

### Concept (stage 2)

- Base everything on the approved brief: role, body type, face, style, colours and the references in `concept/refs/`. Pass reference images to the model as `inputs.referenceImages` and give each one a role by its number in the prompt ("images 1 to 3 show the bear: use them for style only; do not copy its body, ears or colours").
- **Start from the proven sheet prompt, not from scratch** (`kb/research/orb2-vs-family.md`, `kb/research/nb3-prompt-ab.md`): template `tpl.sheet4.house` with system prompt `sys.turnaround.orb2` (`kb.py show` prints both).
- **Image 1 is a real 3D render of a Meshy model** (an ortho render of a shipped tutor's `export/*_web_plain.glb` with `kb/tools_render_ortho.py`), given the role "finish and material only". It was the only change that removed the drawn outlines NB3 copies from concept-art refs, and it gave a bigger head and cleaner glow lines through Meshy [T nb3ab.C_*]. Use at most 3 references, each with one narrow role and a named leak list ("do not copy its chest hexagon"); more refs brought the outlines back.
- A reference you upload with `media_storage` must be passed by its `mediaURL`, not its UUID (NB3 answered "could not be found in storage" for the UUID).
- Generate exactly 4 concepts. **Each concept is one 4-view turnaround sheet made by one prompt**: front, left side, back and right side, in that order, left to right, in one row. Nano Banana 3 keeps one character consistent across the views of a sheet (4 of 4 sheets on the gorilla, 2026-12-13, with 3 views; 4 views is the same method). If a sheet comes out inconsistent, say so and redo it, or fall back to a front-only concept and make the views separately in stage 3.
- Prompt structure that worked (see `characters/gorilla/PROMPTS.md`):
  - `settings.systemPrompt`: the house style and the rules for every image (material, colours, light, background, orthographic views, and what never appears). The model has no negative-prompt field; exclusions go here and in the prompt.
  - The prompt opens with the deliverable and its use ("a character turnaround sheet of a new character for a 3D modeller"), then the references and their roles, then the layout, then the variant's design, then what each view shows.
  - Layout: "exactly four full-body views of the same character in one row, evenly spaced, at the same height and scale, feet on the same ground line, nothing cropped and nothing overlapping", and name each slot: front; the character's own left side in true profile, facing the left edge of the image; back; the character's own right side, facing the right edge.
  - Say what each view must not show ("the chest core is not visible from the back"). For anything on one side only, name the side and the views it shows in ("the antenna is on the character's right: visible in the front, right and back views, hidden in the left").
  - `settings.thinkingLevel: "high"` for sheets.
  - Size: the views must each end up at least 1,024 px tall. Use a wide ratio from the schema's list at 4K, or 2048 x 512-2048 for cheap drafts and upscale the chosen one.
- Every prompt also asks for what 3D generators need:
  - full body, nothing cropped, each view filling its slot;
  - eye-level orthographic-style views, no perspective or foreshortening;
  - a neutral A-pose, arms and legs clear of the body with open background between them, feet apart and flat. Nano Banana 3 ignored "arms out about 30 degrees" for a gorilla; ask for "a clear gap of background between each arm and the body" and check it;
  - soft, even, diffuse studio light, with no cast shadows, rim light, glare or reflections;
  - a plain light-grey background, with no props, text, labels, logos or watermark;
  - simple readable shapes, with no thin dangling parts, loose strands or see-through bits.
- Vary the 4 meaningfully within the brief: put the silhouette difference first and in numbers ("the head is a third of the total height", "the arms reach the ankles"), then the shape language, the face treatment and the colour placement. On the gorilla, three of four came out with the same body when the difference was only in words. References leak their details (Alto's chest hexagon appeared unasked), so list what a variant must not have.
- Save them as `concept/options/1.png` to `4.png`. Keep earlier rounds in `concept/options/round1/` and so on. Log every prompt and result in PROMPTS.md.
- Make one comparison image, `concept/options/compare.png`, with the numbers 1 to 4 under the sheets.
- **Approval stop:** set `Waiting for: pick 1 of 4 concepts`, show `compare.png`, and ask with AskUserQuestion: 1, 2, 3, 4, or "another round". They may also ask for a mix, like "2 with the colours of 4". For another round, ask what to change, then generate 4 new options that keep what they liked, and ask again.
- Record the choice in `brief.md` under `Chosen concept:`: the file, the round, why it was chosen, and the model, task UUID and image UUID (the full prompt is in PROMPTS.md). Copy it to `concept/chosen.png`.

**Concept exit:** row 2 `done`, note `picked <n> (round <r>) <date>`; `Stage: 3 turnaround`, `Next: new-character (views)`, `Waiting for: nothing`, `Current file: concept/chosen.png`. One line to the person, then continue with the views part.

### Views (stage 3)

- Split the chosen sheet into one image per view with Nano Banana 3, with the sheet as image 1: "Image 1 is a character turnaround sheet with four views of one <character>: <the four slots>. Make a single image showing only <the view> (the <position> figure in image 1), on its own. Copy that figure exactly: the same character, view angle, pose, proportions, details and colours. Change nothing about the character. Full body, centred, filling most of the frame with a small even margin, nothing cropped. Plain flat light-grey background, soft even light, no cast shadows. Do not show the other views. No text, labels or borders." 1536 x 1536, default thinking, about $0.06 each. On the gorilla these were near-exact copies. Regenerate rather than crop: a local crop would have to be uploaded, and Meshy refuses uploads.
- Check each view against its slot in the sheet: same parts, same side, nothing added, dropped or moved. "Left" means the character's own left side. For a symmetric character also check that the front is symmetric; if it is not, fix it with an edit ("make the left and right halves mirror-symmetric, matching the right half; change nothing else"), not a local mirror, so the result stays a Runware image.
- If there is no sheet (front-only concept, or a sheet that failed), make each missing view from the front with Nano Banana 3 (character-consistency), one image per view, and pass earlier views back as references as they are made: a reference only carries the side it shows.
- **Screen face: blank the visor before Meshy.** For a character whose eyes come from the app's face screen, make an NB3 edit of the front and the side views that removes only the eyes: "Image 1 is <view>. Remove the eyes from the visor so it is one plain dark glass surface; keep the visor rim, its glow and everything else exactly as it is." (opaque edit, not a layer split: splits also removed Joe's ear glow) [T kb/tests/2026-12-13_meshy_blank_visor]. Meshy then paints a clean visor instead of baked-in eyes. Give Meshy these blank views; keep the originals for reference.
- Save to `views/` as `front.png`, `left.png`, `back.png` and `right.png` (blank-visor versions as `front_blank.png`, ...), at least 1,024 px, and write each view's Runware image UUID in NOTES.md (Meshy needs the UUIDs). Log the prompts in PROMPTS.md.
- **Approval stop:** set `Waiting for: approval of the four views`, show the four side by side, and ask with AskUserQuestion: approve, or which view to redo and why. Redo and ask again until they say yes to these four views.

**Views exit:** row 3 `done`, note `approved <date>`; `Stage: 4 generate`, `Next: new-character (generate)`, `Waiting for: nothing`, `Current file: views/`. One line to the person, then continue with the generate part.

### Generate (stage 4)

- Default: Meshy 7.5 on Runware (`meshy:meshy@7.5`). Read its schema first. The request that won the bake-offs:
  - `inputs.images`: the views' Runware image UUIDs, front first, then left, back and right (2 to 4 images). Three views (front, left, back) are proven; a real right view helps asymmetric characters (not yet tested on Meshy as of 2026-12-13). A mirrored right view added nothing on a symmetric character.
  - `settings`: `textureModel: "meshy-n1"` (stylised base colour, few seams), `pose: "none"`, `imageEnhancement: false`, `topology: "triangle"` (N1 allows no quads), `polyCount: 25000` (needs `remesh: true`), `outputFormat: "GLB"`. Shard2, Alto2 and Orb2 were all picked from `pose: "none"` runs: `a-pose` spread the arms on some characters and not others, and changed the body. `imageEnhancement: false` keeps the views as drawn (blank visor, proportions).
  - About $1.20 a model; it takes a few minutes (poll).
- What to expect: the model faces -Y and is about 1.7 to 1.9 m tall raw (standardize rescales); 25,000 triangles; a closed mesh after a weld; about 2 MB before slimming. Its facets are partly painted, so don't replace its texture with flat materials. Arms come out about 30 degrees from the body whatever the prompt says; the rig and clips handle that. A stylised quadruped's head comes out about 20% smaller and its body slimmer (Shard2); fix the head scale at stage 6 rather than with words.
- **Cost stop:** before the first submission, tell the person the number of variants, the settings and the cost (Meshy about $1.20 each, plus the image calls), and set `Waiting for: OK to spend about $<n>`. Ask with AskUserQuestion; submit nothing until they say yes, and ask again before any extra round. A request from the person that already names the variants and models counts as the yes.
- Make 2 to 4 variants (other seeds, or other views/settings the person picks), each with its own `taskUUID`. Save each untouched to `gen/` (`gen/v1_meshy75.glb`, ...) and write the exact model, settings, task UUID and cost in NOTES.md and PROMPTS.md. Never edit files in `gen/`.
- Inspect each variant (run the check from `inspect-character` with `--out inspect/gen_v<n>`); for a quick side-by-side, `characters/bakeoff/work/standardize.py` and `render_views.py` work on any GLB. Read each report and contact sheet.
- **Approval stop:** set `Waiting for: pick a variant`, show the contact sheets with a line each on what the reports found, and ask with AskUserQuestion which variant to take forward (or to generate again).
- Copy the pick into `work/` (for example `work/v2.glb`) before any change, and note the pick and why in NOTES.md.

### Fallback: Tripo

Use Tripo when the person asks, for a cheap draft, or for a rigid robot that needs separate parts (`generate_parts`, which Meshy doesn't do). Tripo goes through the Tripo Studio MCP (server `tripo`, the Studio plan's credits), not through Runware. Before the first call of a session, read the `tripo` tool schemas (ToolSearch `+tripo`) and build the request from them.
- `tripo_multiview_to_model` takes the views in named slots `front`, `left`, `back`, `right` (front plus at least one other). Each view must be uploaded: `tripo_create_image_upload_grant` (PNG, JPEG or WebP, up to 20 MiB), PUT the file to its `upload_url` with the returned headers, and pass the grant's `object_key`.
- Each submission takes its own `idempotency_key`; reusing one returns the first task. Recover an unknown outcome with `tripo_get_model_task_by_idempotency_key`; never submit a replacement. Poll `tripo_get_model_task`. The tools state no costs and spend credits on every submission.
- As of Dec 2026: `family`, `model_version` and `texture` are required; always set `face_limit` (HD v3.1 defaults to 1,000,000). HD v3.5 is triangles only. `generate_parts` needs `texture: false` and works with triangles; with quads one test failed. Export with `tripo_export_model` then `tripo_get_model_export`; a quad model must go out as FBX to keep its quads.
- Starting points: rigid robots, triangles, face limit about 15,000, texture and PBR on; bending characters, quads, 8,000 to 10,000.
- Credits (confirmed in Tripo Studio's Usage History, 2026-12-12, HD v3.1): multiview to model 15, generate parts 30, quads 5; exports free; failed tasks refunded. Texture 10 (2K) and PBR 5 are estimates. Ask for the cost OK in credits, and check the real charge after the first variant.
- The bake-off budget recipe: Tripo H3.5 on Runware (`tripo:v3.5@0`), 3 to 4 views, `forwardAxis -y`, `removeLighting`, face limit about 15,000, then flat materials (`standardize.py --flat`). It bills the Runware balance, not the Studio credits, so only when the person picks it.

## Exit

The generate part ends the skill. Update STATUS.md:
- row 4: `done`, note `picked v<n> <date>`;
- `Stage: 5 check`, `Next: inspect-character`, `Waiting for: nothing`;
- `Current file:` the `work/` copy of the pick.

Each earlier part's own exit (above) also sets `Current file:` and its `Next:`. Tell the person in one line which variant is in `work/` and that the full check comes next, then invoke `inspect-character`.
