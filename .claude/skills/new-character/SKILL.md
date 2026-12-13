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

## Runware and Tripo: defer, don't hardcode

Model names, parameters and prompt wording change. Images (concepts and views) go through Runware; 3D goes through the Tripo Studio MCP (server `tripo`), which spends the person's Studio plan credits. Don't call Tripo through Runware.

Before each image call, use the Runware skills and MCP instead of anything remembered:
- `runware-models` to pick the current model for the job (image editing with references); `list_models` to confirm it exists.
- `runware-prompting` for the wording for that model.
- `runware-run` and `model_schema` before the first `run` with a model; build the request from the schema.
- `character-consistency` to keep the same character across concepts and views; `controlled-generation` when a pose or silhouette must stay fixed (for example, the same A-pose in every view).

Before the first 3D call of a session, read the `tripo` tool schemas (ToolSearch `+tripo`) and build the request from them, not from the notes in this skill:
- The tools state no credit costs and do not check the balance. Every call that submits work spends credits, so submit only what the stage calls for.
- Each submission takes its own `idempotency_key`. Reusing a key returns the first task, even with changed settings. If a submission's outcome is unknown, recover it with `tripo_get_model_task_by_idempotency_key`; never submit a replacement.
- Tasks are asynchronous: poll `tripo_get_model_task` until it ends. Stay within the plan's concurrency; don't submit a large parallel batch.
- If the `tripo` tools are not available, say so and ask. Use a Runware 3D model (Rodin Gen-2, Hunyuan 3D, Meshy, TRELLIS.2) only when the person chooses it.

## Checklist

Track the steps of the current part as todos. Every later step reads the brief, and NOTES.md records decisions and the reasons for them.

### Concept (stage 2)

- Base everything on the approved brief: role, body type, face, style, colours and the references in `concept/refs/`. Pass the reference images to the image model where it accepts references (character-consistency).
- Generate exactly 4 sample concepts. Vary them meaningfully within the brief, not four near-duplicates. For example, change the silhouette or proportions, the shape language (round or angular), how the face is treated, and how the brief's colours are placed. Keep everything the brief fixes. Every prompt also asks for what 3D generators need:
  - one character, full body, nothing cropped, centred, filling most of the frame;
  - an eye-level orthographic-style view, no perspective or foreshortening, no dramatic angle;
  - a neutral A-pose (T-pose also works), arms and legs clear of the body, feet apart and flat;
  - soft, even, diffuse studio light, with no cast shadows, rim light, glare or reflections (they get baked in as fake shape);
  - a plain light-grey or white background, with no props, text, logos or watermark;
  - simple readable shapes, with no thin dangling parts, loose hair strands or see-through bits.
- Save them as `concept/options/1.png` to `4.png`. Keep earlier rounds in `concept/options/round1/` and so on.
- Make one side-by-side comparison image, `concept/options/compare.png`, with the numbers 1 to 4 under the images. The four images use the same height and background.
- **Approval stop:** set `Waiting for: pick 1 of 4 concepts`, show `compare.png`, and ask with AskUserQuestion: 1, 2, 3, 4, or "another round". They may also ask for a mix, like "2 with the colours of 4". For another round, ask what to change, then generate 4 new options that keep what they liked, and ask again.
- Record the choice in `brief.md` under `Chosen concept:`: the file, the round, why it was chosen, and the prompt and model that made it. Copy it to `concept/chosen.png`.

**Concept exit:** row 2 `done`, note `picked <n> (round <r>) <date>`; `Stage: 3 turnaround`, `Next: new-character (views)`, `Waiting for: nothing`, `Current file: concept/chosen.png`. One line to the person, then continue with the views part.

### Views (stage 3)

- Mirror `concept/chosen.png` so it is exactly symmetric, and save it as `concept/front_sym.png`. Floater's uneven arms came from an unmirrored front.
- Make left, back and right from `front_sym.png` as the reference (character-consistency), one image per view, not one combined sheet. Keep the same pose, scale, framing, light, background and style. Tripo merges details that conflict, and differences between views come back as seams.
- "Left" means the character's own left side as seen from that side. After the first generation, check that the views landed on the right sides.
- Instead, Tripo can make the four views from one image: `tripo_generate_multiview_images` on the Tripo Studio MCP (upload `front_sym.png` with `tripo_create_image_upload_grant`, pass its `object_key` as `image_key`, poll `tripo_get_image_task`, then download each view with `tripo_get_image_asset`). Tripo Studio's own multiview tool does the same by hand. Try it when the Runware views drift.
- Save to `views/` as `front.png`, `left.png`, `back.png` and `right.png`, at least 1,024 px. Put the four side by side and redo any view that adds, drops or moves a part.
- **Approval stop:** set `Waiting for: approval of the four views`, show the four side by side, and ask with AskUserQuestion: approve, or which view to redo and why. Redo and ask again until they say yes to these four views.

**Views exit:** row 3 `done`, note `approved <date>`; `Stage: 4 generate`, `Next: new-character (generate)`, `Waiting for: nothing`, `Current file: views/`. One line to the person, then continue with the generate part.

### Generate (stage 4)

- Use Tripo multiview through the Tripo Studio MCP: `tripo_multiview_to_model`. The views go in four named slots, `front`, `left`, `back` and `right`; front is required, plus at least one other. (Tripo Studio by hand works too.)
- Each view must be an uploaded image: get a grant with `tripo_create_image_upload_grant` (PNG, JPEG or WebP, up to 20 MiB), PUT the file to its `upload_url` with the returned headers, and pass the grant's `object_key` in the slot. Views that Tripo generated itself must be downloaded and uploaded again the same way first.
- Read the tool's schema for the current settings. As of Dec 2026:
  - `family` (`hd` or `smart_mesh`), `model_version` and `texture` are required. HD `v3.1-20260211` is the same Tripo v3.1 as before.
  - `face_limit` is a request, not a guarantee. On HD v3.1: triangles 500 to 1,000,000 (the default when omitted is 1,000,000, so always set it), quads 500 to 50,000. HD v3.5 is triangles only. HD v3.0 and v2.5 have a triangle minimum of 20,000. Smart Mesh Nexus v2: triangles 500 to 50,000, quads 500 to 25,000; Nexus v1: triangles only, 500 to 20,000.
  - `generate_parts` (HD only) gives separate parts, which suit a rigid robot whose parts get parented to bones. It needs `texture: false` and a `segmentation_granularity`, so no texture or PBR comes with it. The schema does not say whether it combines with `quad`. One test (2026-12-13, HD v3.1, Shard's four views, `balanced`, `quad: true`, face limit 10,000) was accepted at submission and then failed after 44 seconds with no error text and no model (the person saw no charge for the failed task in Tripo Studio). The same submission with `quad: false` succeeded in 51 seconds: 13 parts named `tripo_part_0` to `tripo_part_12`, 9,872 triangles in total, so the face limit covers all parts together. So use triangles with `generate_parts`; parts with quads probably fails (one run each, not proof). `tripo_get_model_asset` returned no part names for that model (`parts_known: false`); read the names from the exported GLB.
  - `pbr`, `texture_quality` and `delight` need `texture: true`. `texture_quality: standard` is 2K, which is enough: the budget is 1,024 px.
  - The task returns a model id, not a file. Get the file with `tripo_export_model` (`format` glb or fbx; fbx also needs `texture_packaging`, and `fbx_preset: blender` suits this workshop; `texture_size: 1024` is available), then `tripo_get_model_export` with the task's `export_id` for a short-lived download link.
  - Format is now chosen at export, not by `quad`. glTF stores triangles only, so export a quad model as FBX to keep the quads, and check the face type in the report.
  - An exported GLB may use `EXT_meshopt_compression`. If the check cannot import it, decode a copy in `inspect/` with `gltf-transform copy`; the file in `gen/` stays as downloaded.
- Defaults to start from (all within HD v3.1's limits):
  - Rigid robots: triangles with a face limit of about 15,000, texture and PBR on. Not on HD v3.0 or v2.5, whose minimum is 20,000.
  - Characters that bend: quads with a face limit of 8,000 to 10,000. Not on HD v3.5 or Nexus v1, which have no quads.
- **Cost stop:** before the first submission, work out the estimated credits for the variants you plan and set `Waiting for: OK to spend about <n> credits`. Tell the person the number of variants, the settings of each and the estimate, and ask with AskUserQuestion. Submit nothing until they say yes; ask again before any extra round.
  - The tools state no costs. Tripo's reference estimates (the `credit-rules.md` in its Tripo-Studio-MCP repo, read Dec 2026): multiview to model 15 on HD v3.1, v3.0 and v2.5, 30 on HD v3.5, 35 or 100 on Smart Mesh; 2K texture 10 (4K 20, 8K 30); PBR 5; quads on HD 5; detailed geometry 15; generate parts 30. Export and Tripo's own multiview images are free.
  - Confirmed against the Usage History in Tripo Studio (2026-12-12, HD v3.1): multiview to model 15, generate parts 30 (listed as "Model Generation"), quads 5 (listed as "Retopology"), and a GLB export through the MCP added no line. A failed task is listed as "Failed (Credit Returned)", so it costs nothing. The texture, PBR, v3.5 and Smart Mesh figures are still estimates.
  - So a default variant is about 30 credits with triangles, texture and PBR, and about 35 with quads.
  - The real charges are in Tripo Studio under the credit balance, Usage History: one line per charge with its type, amount and status.
  - After the first variant ends, ask the person to read the balance change in Tripo Studio, and write the real cost in NOTES.md. If it differs from the estimate, say so before submitting the rest.
- Make 2 to 4 variants, each its own submission with its own `idempotency_key`. Save each one untouched to `gen/` (`gen/v1.glb`, ...) and write the exact model and settings in NOTES.md. Never edit files in `gen/`.
- Inspect each variant (run the check from `inspect-character` with `--out inspect/gen_v<n>`), and read each report and contact sheet.
- **Approval stop:** set `Waiting for: pick a variant`, show the contact sheets with a line each on what the reports found, and ask with AskUserQuestion which variant to take forward (or to generate again).
- Copy the pick into `work/` (for example `work/v2.glb`) before any change, and note the pick and why in NOTES.md.

## Exit

The generate part ends the skill. Update STATUS.md:
- row 4: `done`, note `picked v<n> <date>`;
- `Stage: 5 check`, `Next: inspect-character`, `Waiting for: nothing`;
- `Current file:` the `work/` copy of the pick.

Each earlier part's own exit (above) also sets `Current file:` and its `Next:`. Tell the person in one line which variant is in `work/` and that the full check comes next, then invoke `inspect-character`.
