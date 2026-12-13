---
name: Nano Banana 3, layers
description: What NB3 layer decomposition is, how to call it on Runware, our tests and pipeline uses
---
# Nano Banana 3: layers

## What it is
- NB3 can return an image as a **background plate plus each object on its own transparent layer**, filling in what was hidden behind each object. Google's announcement: a flat image "split into separate background, object, and text layers"; the model "fills in what was hidden behind each piece". [V Google blog]
- It is **prompt-driven: there is no layers parameter.** Ask for it in the prompt; with a reference image the same sentence splits that image. Google's own example prompt is just "Decompose the layers in this image." with `thinking_level: high`. [V Google Cloud dev guide, V Runware layer guide]
- Separate from layers: transparent single assets (`settings.background: transparent`), layered SVG (`outputFormat: SVG`, Google task `svg_layering`), and masked edits. See `other-features.md`.

## Calling it on Runware [V Runware layer guide, T]
- Request: `positivePrompt` with the split sentence, `inputs.referenceImages: [<uuid>]` to split an existing image, `outputFormat: PNG` (or WEBP; JPG gives each layer a solid background and is still billed), `resolution` or `width`/`height`, `settings.thinkingLevel: high`.
- Response: `imageUUID`/`imageURL` is usually the background plate; `outputs.layers[]` = `{uuid, url, zIndex}` back to front. Each layer is full-canvas, same size as the image, object at its original position, transparent elsewhere. Stack by zIndex at (0, 0).
- In one Runware run the full scene came first and the plate was zIndex 1; a community test saw the background last. Check: the plate is the one with no transparent pixels. [V Runware, C Overchat]
- **Don't set `background: transparent` on a split**: it makes the plate transparent too. [C dev.to/CodingCatDev, C agentspulse]
- Count: the model decides, usually 3 to 6; same prompt can give different counts. Listing the layers you want in order makes the split follow your list (we got exactly 5 named parts, and exactly 2 in the face test). Loop over `outputs.layers`, never assume a count. [V, T]
- Cost: every returned image is billed at the size tier. Plate + 5 parts at 1K = $0.24 with high thinking. Pick the size before splitting. [V, T]
- Clean-up: layers can carry faint specks; set alpha below ~25% (Runware layer guide) or ~6% (transparent guide, for trimming) to 0. [V]
- Takes more than 60 s with high thinking: async + poll. [T]
- Limits seen by others: shadows and reflections are lost when objects are moved; busy scenes get grouped (two gulls on one layer); restacking changes 6 to 15% of pixels; a mismatched aspect ratio crops and zooms. [C Overchat] Our restack of the 5-part split changed 4% of pixels. [T]

## Our tests (2026-12-13, `tests/2026-12-13_nb3_layers/`)
- **A, body-part split** [T kbtest.2026-12-13.A_parts]: Joe's front view into head, torso, right arm, left arm, legs. Got exactly those five as clean transparent layers plus an empty background plate. Hidden areas were invented sensibly: the torso layer has a hollow neck socket and shoulder sockets where the head and arms covered it.
- **B, blank visor** [T kbtest.2026-12-13.B_blank_visor]: Joe into (robot with an empty dark-glass face plate) + (eyes and glowing rim). Clean: eyes and rim removed, glass reflection painted in, eyes layer in place.
- **C, transparent eye sprites** (not a split, `background: transparent`): six expressions in a 3x2 grid with true alpha and soft glow. Arc directions came out flipped (see prompting.md).
- **D, normal map by prompt** (not a split): a plausible camera-space normal map of Joe.

## How layers can help the pipeline [I unless marked]
1. **Blank-visor views for FaceScreen tutors.** Split each turnaround view into body (blank plate) + face, and send only the blank-plate views to Meshy. Today Meshy bakes the eyes into the visor texture and we paint them out; with this, the 3D texture starts clean and the eyes layer becomes the FaceScreen design. Test B shows the split works on one view; next test: run it on all 3 or 4 views of one character and check the plates match, then one Meshy run ($1.20).
2. **Part sheets for rigid robots.** Our robots are rigid parts on bones (CLAUDE.md). A part split gives each part as its own image with the hidden joints filled in (test A). Two uses: (a) a reference for cutting the Meshy mesh into parts in Blender (where the neck and shoulder sockets are), (b) generating parts separately in 3D for clean pivots and no fused arms. (b) needs each part shown from 3 views, so split all views of a sheet the same way; check consistency first.
3. **Separating accessories and outfits.** For sellable characters (market/demand.md: outfit compatibility and toggles sell), split a dressed concept into body / outfit / hair / accessory layers to get a clean base body plus each garment as its own design, much like StdGEN's body-clothes-hair decomposition (research/papers.md). The body layer gives an "undressed" base to generate as a separate mesh.
4. **Clean views.** A split of a concept with a busy background gives the character alone on a transparent layer; or generate views with `background: transparent`. Whether Meshy handles alpha PNGs better than light-grey backgrounds is untested.
5. **Silhouette QA.** The alpha of a character layer is a clean silhouette. Compare it with an orthographic render of the 3D model (front/side) to measure the proportion drift we saw on Shard (head ~20% smaller) with a number, not by eye. Cheap: one split or transparent view per side.
6. **Texture and glow masks.** Ask for the glowing seams as their own layer to get an emission mask that lines up with the view; useful when projecting or checking emission maps in Blender.
7. **Store and marketing images.** Layers let us put a rendered character on different backgrounds for store pages without re-rendering. Transparent PNG thumbnails suit itch.io/Booth listings.

## Prompt patterns that worked
- "Split image 1 into layers: a background plate, and each of these parts ... as its own layer on a transparent background, at its exact position in image 1: 1, ...; 2, ...; Fill in what is hidden behind each part. Do not move, resize or redraw any part." [T]
- Name sides from the character's point of view and add the viewer's side in brackets: "the robot's right arm (on the viewer's left)". Came out right. [T]
- For a part that must change in the layer ("face plate left empty as plain smooth dark glass, with no eyes and no glowing rim"), describe the new state of that layer explicitly. [T]
Full requests: `recipes.md`.
