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

Model names, parameters and prompt wording change. Before each image or 3D call, use the Runware skills and MCP instead of anything remembered:
- `runware-models` to pick the current model for the job (image editing with references, or 3D); `list_models` to confirm it exists.
- `runware-prompting` for the wording for that model.
- `runware-run` and `model_schema` before the first `run` with a model; build the request from the schema.
- `character-consistency` to keep the same character across concepts and views; `controlled-generation` when a pose or silhouette must stay fixed (for example, the same A-pose in every view).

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
- Instead, Tripo can make the four views from one image (Tripo Studio's multiview tool, or the Tripo image-to-multiview API). Try it when the Runware views drift.
- Save to `views/` as `front.png`, `left.png`, `back.png` and `right.png`, at least 1,024 px. Put the four side by side and redo any view that adds, drops or moves a part.
- **Approval stop:** set `Waiting for: approval of the four views`, show the four side by side, and ask with AskUserQuestion: approve, or which view to redo and why. Redo and ask again until they say yes to these four views.

**Views exit:** row 3 `done`, note `approved <date>`; `Stage: 4 generate`, `Next: new-character (generate)`, `Waiting for: nothing`, `Current file: views/`. One line to the person, then continue with the generate part.

### Generate (stage 4)

- Use Tripo multiview with the views in the order front, left, back, right. Front is required, plus at least one other. Use Tripo Studio, or the Tripo model on Runware, which takes up to 4 images.
- Check `model_schema` for the current settings. As of Dec 2026, on Tripo v3.1 through Runware:
  - `quad: true` returns FBX only, with a face limit of 500 to 10,000. Without quads it returns GLB, with a face limit of up to 20,000.
  - `generateParts` gives separate parts, which suit a rigid robot whose parts get parented to bones. It cannot be combined with texture or quads.
- Defaults to start from:
  - Rigid robots: triangles with a face limit of about 15,000, texture and PBR on.
  - Characters that bend: quads with a face limit of 8,000 to 10,000.
- Make 2 to 4 variants. Save each one untouched to `gen/` (`gen/v1.glb`, ...) and write the exact model and settings in NOTES.md. Never edit files in `gen/`.
- Inspect each variant (run the check from `inspect-character` with `--out inspect/gen_v<n>`), and read each report and contact sheet.
- **Approval stop:** set `Waiting for: pick a variant`, show the contact sheets with a line each on what the reports found, and ask with AskUserQuestion which variant to take forward (or to generate again).
- Copy the pick into `work/` (for example `work/v2.glb`) before any change, and note the pick and why in NOTES.md.

## Exit

The generate part ends the skill. Update STATUS.md:
- row 4: `done`, note `picked v<n> <date>`;
- `Stage: 5 check`, `Next: inspect-character`, `Waiting for: nothing`;
- `Current file:` the `work/` copy of the pick.

Each earlier part's own exit (above) also sets `Current file:` and its `Next:`. Tell the person in one line which variant is in `work/` and that the full check comes next, then invoke `inspect-character`.
