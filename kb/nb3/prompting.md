---
name: Nano Banana 3, prompting
description: How to write NB3 prompts for characters, from official guides, community guides and our runs
---
# Nano Banana 3: prompting

Official guidance first, then what our runs taught us. Runware's NB3 guides (prompting, subject consistency, multi-reference, text and layouts) and Google Cloud's developer guide are the primary sources; see `sources.md`.

## Shape of a prompt
- **Open with the deliverable and its use**: "A character turnaround sheet for a 3D modeller ..." The model fills in anything the prompt leaves out. [V Runware prompting]
- Write full sentences, not keyword lists. 2 to 3 sentences minimum for simple images; long structured briefs for sheets. [V Runware, C OpenArt]
- For complex images, write it as ordered steps or labelled parts: layout first, then the subject, then details anchored to things already placed. OpenArt suggests labelled blocks (SCENE, SUBJECT, LAYOUT, TEXT, STYLE). [V Runware, C OpenArt]
- **Give every item a count and a place.** Say "exactly", and describe grids as rows ("two rows of three"). Raise `thinkingLevel` to `high` for counted items and layouts. [V Runware] Our sheets and sprite grid all came out with the right count at high thinking. [T joe.r1.sheet1, kbtest.2026-12-13.C_eye_sprites]
- **Colours as hex codes** (#4FE3F0), never "brand blue". [C OpenArt, C Atlabs; our system prompts use hex and colours land, T shard2.r1.*]
- Prefer positive phrasing: "an empty street" beats "no cars". [C OpenArt] There is no negative prompt; exclusions that must hold go in the system prompt. [V] Our "Never: ..." lists in the system prompt worked (no text, no props across 8 sheets). [T]
- Words that must appear go in quotes with the font named. We normally want no text at all: say "No text, labels or borders." [V, T]
- Keep the number of key details per prompt small; change one thing per edit. [C Atlabs, C OpenArt]

## System prompt
- `settings.systemPrompt` holds rules for every image in a batch: house style, light, camera, what never appears. Keep the user prompt to the subject. Anything put in the system prompt appears in every image, so no one-off details there. [V Runware]
- Our house-style system prompt for the robot family is template `sys.turnaround.orb2` (robots), or `sys.turnaround.shard2` (robot animals) (`kb.py template <id>`). Change the glow hex and the look-alike list per character. [T]

## Best result so far: Orb2
Orb2 is the best character yet (Will, 2026-12-13). Why, and what to copy: `research/orb2-vs-family.md`. In short: design from simple hard-surface parts with glow on their edges; current NB3 sheets as refs with one narrow job each, plus a named leak list; a face plate that covers most of the head; blank-visor views; Meshy `pose: none`, `imageEnhancement: false`. Start sheets from `tpl.sheet4.house`. [T orb2.*]

## References
- Reference order is the numbering: the first is "image 1". Name each image by number, say what it shows and what it is for, and what NOT to take from it. [V Runware multi-reference]
- Name what to keep by category ("keep the proportions, colours, face plate and seam layout"). [V Runware subject consistency]
- A reference carries only the side it shows; hidden sides are invented. For a full turn, make the missing view and feed it back as a reference. [V]
- **Narrow roles and a named leak list stop leaks, not just fewer refs.** Three Alto views with the loose role "style family" pushed Alto's chest hex, wrist bands and knee plates into every gorilla variant. Two references with stated roles leaked nothing on Shard. Orb2 used three refs, each with one narrow job ("match its material finish, facet size, seam thickness..."), plus "Do not copy anything of their bodies, ears, muzzles, chest hexagon, wrist or ankle bands, star mark or colours; the glow is crimson, not amber, cyan or silver". Nothing leaked in 6 sheets. [T joe.r1.findings, shard2.r1.findings, orb2.r1.*]
- Use the newest NB3 sheets in the target style as refs (Orb2 used Alto2's sheet), not older NB2.1-era concepts. [T]
- **Words don't beat the refs' drawing style, but a render ref does.** "3D render, no outlines" kept the outlined look of the family refs [T orb2.r2.findings]. Making image 1 a real 3D render (an ortho render of a Meshy model in the target finish) gave the first sheet with no outlines, a bigger head (42 to 47%) and cleaner seams [T nb3ab.C_render_ref]. Keep at most 3 refs: adding a mannequin guide and drawn refs brought outlines back [T nb3ab.E_combined]. Details: `research/nb3-prompt-ab.md`.
- A strong ref feature leaks even when named in the leak list (Alto's chest hexagon, even with "a small round dot" asked for). Pick refs that don't show what you don't want. [T nb3ab.*]
- Pass a `media_storage` upload as its `mediaURL`; its UUID as a reference failed with "could not be found in storage". [T nb3ab.C_render_ref]
- There is no style-reference input: describe the look in words, or say "use image N only for the style". [V]
- Pose carries over from the input image (model card). To change pose, describe it concretely and, if needed, give a pose reference. [V + I]

## Turnaround sheets (our main use)
- One prompt can make a consistent 3-view or 4-view sheet: 8 of 8 sheets were consistent. Order the slots explicitly ("from left to right: 1 the front view ... 4 the right side, head pointing at the right edge"). Side views came out on the correct side every time. [T joe.r1.*, shard2.r1.*]
- Say what each view must not show ("the face plate appears only in the front and side views, never in the back view"). This stops front details being copied to the back. [T]
- Same scale, feet on one ground line, nothing overlapping, plain light-grey background, soft even light, no cast shadows, orthographic. [T]
- **Pose**: "neutral A-pose, arms out 30 degrees" was ignored for the gorilla. "A clear gap of open background between each arm and the body / between the legs / under the belly" worked for Shard. Check gaps before 3D. [T joe.r1.findings, shard2.r1.sheet1]
- **Variety**: variants drift to one body with different colours. Put the silhouette difference first, and pair numbers with comparisons ("legs as short as the head is tall"); numbers alone ("head a third of the height") were underweighted. [T]
- Placement words: a mark "above the face plate" lands on the plate; say "on top of the head between the ears, clear of the face plate". [T shard2.r1.findings]
- Small parts get reinterpreted: "knuckle pads" became fingertip dots, "mitten fists" half-open hands. Describe the shape: "closed round fists with no separate fingers". [T]
- Arcs: "upward arcs" became arches and "downward arcs" cups, the opposite of what we meant for eyes. Describe shapes by a picture ("an arch like an upside-down U"). [T kbtest.2026-12-13.C_eye_sprites]
- Labelled blocks (TASK / REFERENCES / LAYOUT / PROPORTIONS / POSE / DESIGN / VIEW RULES / LOOK) are fine for readability, but they only gave a small gain (head 42 to 46%). A mannequin proportion guide didn't change the arm angle (still ~30 degrees). NB3 is very repeatable: the same prompt and refs gave a near-identical sheet. [T nb3ab.*]
- Each view in a 2048x1024 sheet is only ~680 px wide. For the 3D step, split views at 1536 (recipe `split`), or make the sheet at 4K. [T]

## Edits
- Base image as image 1 with "keep everything about image 1 exactly as it is: ...", a second image for one part only ("image 2 is only a reference for the ruff's shape; copy nothing else"). Added the ruff to all four views with no leakage, for $0.09. [T shard2.r4.mixA]
- One change per edit, check at full size before the next. [C OpenArt]
- Masked edits keep the change inside a white-on-black PNG mask; the rest is re-rendered slightly, so composite back over the original for pixel-exact preservation. [V Runware masked edits]

## Thinking level
- `high` for layouts, sheets, counted items and layer splits (Google's own examples use high for decomposition). `medium` (default) was enough for single-view splits from a sheet. `minimal` for quick drafts only. Record the level in every run. [V, T]

## Sizes
- Draft at 1K, final at 2K; 4K/8K only for print or cropping. A 4K sheet (6122x2624) had the same design and look as 2K, only more pixels, for +52% cost. [T nb3ab.A_4k] 8K upscale needs a 2K input. [V]
- Joe's front view (1536x1536) worked as the source for 1K layer and perception tasks. [T]
