---
name: Nano Banana 3, other features
description: Transparency, masks, SVG, upscale, depth/normals and search grounding in NB3
---
# Nano Banana 3: other features

## Transparent backgrounds [V Runware transparent guide]
- `settings.background: transparent` with `outputFormat` PNG, WEBP or SVG (omitting outputFormat fails). Set it explicitly on edits too; `auto` may add a backdrop.
- Prompt: describe subject and light, end with "isolated on a transparent background". Don't write "checkerboard" (it gets painted), "white/black/solid background" (fringes).
- Check every asset on a light and a dark tile. An "opaque" PNG can still be RGBA; check the alpha range, not the file type.
- Glass and sheer fabric come out opaque in alpha (painted see-through); only steam came back partly transparent. Plan glassy parts as opaque. Relevant to our smoky-glass robots: their glass is opaque anyway.
- Sprite sheets: wide gaps between items; treat alpha below ~16 as empty when slicing.
- Our eye-sprite test: true alpha including a soft glow halo. [T kbtest.2026-12-13.C_eye_sprites]

## Masked edits [V Runware masked edits, V Google dev guide]
- `inputs.maskImage` PNG, white = edit, black = keep (red channel >= 128 counts as white), same size as the first reference, no antialiasing. Base image 512x512 up to the 2K area, ratio up to 8:1.
- Describe only the white area. The black area is held but re-rendered: composite the result back over the original with the mask for pixel-exact keeps.
- Feathered masks don't blend; light and shadow from the edit don't spread outside; reflections of the old content stay.
- Google also supports soft "doodle" edits: draw arrows or boxes on the image and describe the change. On Runware that is just a reference image with markup. Send the clean image first, then the marked copy, so markup doesn't bleed in. [C dev.to]
- Uses for us [I]: change one part of a chosen sheet (a ear shape) without regenerating the sheet; fix a single view's mistake before Meshy.

## Layered SVG [V Runware schema, V Google]
- `outputFormat: SVG` on Runware (Google task `svg_layering`). Returns an SVG with `<g>` groups and editable text; pictures inside are embedded rasters, not vectors. [C Overchat: a 13 MB file; fonts load from Google Fonts]
- No search grounding, no mask, single-turn only.
- Uses for us [I]: store banners and thumbnails with editable text; not useful for textures.

## Upscale [V]
- `settings.task: upscale` with one reference and `resolution` 2K/4K/8K; no prompt. Each side grows at most 4x. 8K needs a >2 MP input; chain 1K -> 2K -> 8K.
- Use [I]: upscale a chosen 1536 view to 4K before Meshy if a model needs more detail, or for store renders.

## Depth, normals, segmentation ("dense perception")
- Google's research version (Vision Banana, research/papers.md) and fal.ai's NB3 endpoint offer instance segmentation, metric depth and surface normals as RGB images, aligned 1:1 with the input. [V paper, C fal.ai listing]
- Runware has no task for it, but asking in the prompt works: our 1K normal map of Joe is plausible and aligned. [T kbtest.2026-12-13.D_normals] Colour conventions are not verified: don't decode to numbers or bake from it until checked against a known shape.
- Uses for us [I]: shape QA (compare normal/depth of the concept with the same of a render of the Meshy model, to catch drift); a segmentation map per view to label parts (head, arms, legs) for cutting a mesh into rigid parts.

## Search grounding [V]
- `settings.webSearch` / `settings.imageSearch` ($0.014 per query). Leave both off for original characters: grounding pulls in real-world looks, the opposite of what we want, and could pull in someone else's IP. [I]

## Video input [V]
- Up to 10 reference videos (URL, UUID or YouTube). Possible use [I]: give a turntable video of a 3D model to make a matching concept sheet after edits.
