---
name: Nano Banana 3, model facts
description: Runware fields, sizes, prices, limits and response shape for google:gemini-nano-banana@3
---
# Nano Banana 3: model facts

Read 2026-12-13. Re-check `model_schema` before relying on any field; schemas change.

## Identity
- Runware AIR `google:gemini-nano-banana@3`; Google's id `gemini-nano-banana-3`. Released 2026-12-08, GA. [V]
- DeepMind's card says it is adapted from Gemini 3.6 Flash. Inputs: text, images, video. Knowledge cutoff March 2026. [V]
- Every output carries a SynthID watermark and C2PA Content Credentials. [V] This matters when selling: see `market/licensing.md`.

## Runware request fields (live schema, 2026-12-13) [V]
- `positivePrompt` (up to 45,000 characters per the guide). No negative prompt field.
- `inputs.referenceImages`: up to 14 (Google: at most 10 object images and 4 character images). UUIDs of earlier Runware images work, no upload. `inputs.referenceVideos` also accepted. `inputs.maskImage` for masked edits (applies to the first reference).
- Size: `width` + `height` (any 512 to 2048 is generated exactly; outside that, one of the listed sizes), or `resolution` `1K | 2K | 4K | 8K` (with a reference image it keeps the reference's aspect ratio). Not both.
- `outputFormat` `JPG` (default) `| PNG | WEBP | SVG`. Use PNG for anything with alpha or layers.
- `settings.systemPrompt` (up to 50,000 chars), `settings.thinkingLevel` `minimal | medium (default) | high`, `settings.background` `auto | opaque | transparent`, `settings.task` `upscale` (only task Runware exposes), `settings.webSearch`, `settings.imageSearch`, `settings.safetyTolerance`.
- `numberResults` gives variations with different seeds. There is no seed field.
- Upscale takes no prompt, system prompt, thinking level, background, mask or video. SVG output takes no search and no mask.
- Google's API also has `svg_layering` and `upscale` tasks and a Google-side mask annotation; Runware maps SVG to `outputFormat: SVG`. [V]

## Response
- `imageUUID`, `imageURL`, `cost` (with `includeCost`). Layer splits add `outputs.layers[]` of `{uuid, url, zIndex}`; zIndex 1 sits right above the main image. [V][T kbtest.2026-12-13.A_parts]
- `run()` on the MCP times out at 60 s while the job continues: always send your own `taskUUID` with `deliveryMethod: "async"` and poll `get_task_details`. Layer splits with high thinking took over 60 s. [T]
- `im.runware.ai` is blocked from the cloud sandbox and the Cowork VM; download with `curl` on the Mac (Desktop Commander). [T]

## Price (Runware list, 2026-12-13) [V]
- Per output image: 1K $0.0336, 2K $0.0504, 4K $0.1134, 8K $0.3402; plus $0.00168 per input image and token charges (thinking adds). Search grounding $0.014 per query.
- Seen in practice [T]: 2048x1024 sheet with 4 refs and high thinking $0.11 to $0.13; 1536 split view $0.06; 1K layer split with 5 parts $0.24 (every layer is billed as an image); transparent 1536x1024 sprite sheet $0.09; 1K normal map $0.06.

## Known limits (DeepMind model card) [V]
- Small text blurs at 1K; long paragraphs render poorly. Use 2K for fine detail.
- Character consistency "isn't always perfect".
- Pose carry-over: the input image's pose tends to persist in the output. This explains why the A-pose gets ignored when references are in a relaxed pose. [V + I]
- Occasional left/right confusion. Check side views.
- Weaker on 3D reasoning. Hidden sides of a character are invented; give a reference for every side that must be right. [V]
- Stylization scores below Nano Banana 2.1 (1040 vs 1098 Elo). If a look is very stylised, NB 2.1 may follow it better. [V + I]
- Layer decomposition leads its benchmark (1109 vs 997 for GPT-Image-2.5); transparency 0.93 vs 0.43 for NB 2.1. [V]
