---
name: Nano Banana 3, recipes
description: Copy-paste Runware requests for NB3 jobs in the character pipeline, each from a logged run
---
# Nano Banana 3: recipes

Each recipe is a request that worked. Always add your own `taskUUID` and `deliveryMethod: "async"`, poll `get_task_details`, and log the run. Full prompt text: `python3 kb/kb.py show <run id>` or `template <id>`.

## 1. Four-view concept sheet (stage 2)
Best: `orb2.r1.sheet1` (picked, best character so far). Templates `sys.turnaround.orb2` + `tpl.sheet4.house` (generalised) or `tpl.sheet4.orb2` (as run). Earlier: `shard2.r1.sheet3`.
```json
{"model":"google:gemini-nano-banana@3","width":2048,"height":768,"outputFormat":"PNG",
 "settings":{"thinkingLevel":"high","systemPrompt":"<template sys.turnaround.shard2, adapted to the character family>"},
 "inputs":{"referenceImages":["<identity ref>","<quality-standard ref>"]},
 "positivePrompt":"<template tpl.sheet4.shard2 with {VARIANT}>"}
```
- Biped: 2048x1024 per 3 views or wider for 4 (each view ~512 to 680 px wide). Quadruped: 2048x768 per 4 views.
- Two or three references, each with one narrow role, plus a named leak list. Best image 1 (2026-12-13): a clean ortho render of a Meshy model in the target finish, passed by URL, as the finish and render style ref ("render this sheet the same way, with no drawn outlines"). This removes the drawn-outline look (`nb3ab.C_render_ref`). Before that, image 1 was Joe's front view as the quality standard. Variant paragraphs lead with silhouette differences and build from simple named parts.

## 2. Split a sheet into single views (stage 3)
From `joe.r2.split1_front`, `shard2.r5.split_*`. 1536x1536 PNG, default thinking, reference = the sheet. Prompt template `tpl.split4.shard2` (`{VIEW}`, `{EXTRA}`). About $0.06 each. Regenerate instead of cropping: Meshy accepts only images made on Runware.

## 3. Add or change one part across all views
From `shard2.r4.mixA`. Refs: 1 base sheet (keep everything), 2 the donor (part shape only). Same size as the sheet, thinking high, no system prompt, ~$0.09. Template `tpl.edit_add_part.shard2`.

## 4. Blank visor + face layer (for FaceScreen characters)
From `kbtest.2026-12-13.B_blank_visor`. One view at a time.
```json
{"model":"google:gemini-nano-banana@3","resolution":"1K","outputFormat":"PNG",
 "settings":{"thinkingLevel":"high"},
 "inputs":{"referenceImages":["<view uuid>"]},
 "positivePrompt":"Image 1 is the <view> of <character> with a dark glass face plate, glowing eyes and a glowing rim around the plate. Split image 1 into layers: a background plate; the whole <character> as one layer on a transparent background, with its face plate left empty as plain smooth dark glass, with no eyes and no glowing rim; and the glowing eyes together with the glowing face-plate rim as their own layer on a transparent background. Keep every layer at its exact position in image 1. Do not move, resize or redraw the <character>."}
```
- Use the views' own size (`resolution` matching their tier) when the output feeds Meshy. Untested yet: whether Meshy takes the transparent layer directly, or needs it composited on light grey (do that with a cheap NB3 edit so the image is a Runware image).

## 5. Body-part split (rigid robots)
From `kbtest.2026-12-13.A_parts`. Same shape as recipe 4; list the parts in order, name sides as "the robot's right arm (on the viewer's left)", end with "Fill in what is hidden behind each part. Do not move, resize or redraw any part." ~$0.24 at 1K for 5 parts.

## 6. Face-screen expression sprites
From `kbtest.2026-12-13.C_eye_sprites`. 1536x1024 PNG, `background: transparent`, thinking high. Grid in rows with "wide empty gaps between cells", glow colour as hex, "no mouth, no face outline", "isolated on a transparent background". Describe arc shapes by picture, not up/down.

## 7. Normal map of a view (QA only)
From `kbtest.2026-12-13.D_normals`. 1K, thinking high, reference = the view; prompt spells out the RGB encoding and a flat 128,128,255 background.

## 8. Upscale a view
`{"model":"google:gemini-nano-banana@3","settings":{"task":"upscale"},"inputs":{"referenceImages":["<uuid>"]},"resolution":"4K","outputFormat":"PNG"}`. No prompt. Not yet used by us. [V]
