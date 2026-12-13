# Shard rebuild (shard2): prompts log

Rebuild of Shard to Joe's standard (Will, 2026-12-13). Brief kept as is: `characters/shard/concept/brief.md` (Will confirmed 2026-12-13). The live Shard in `characters/shard/` is left untouched. Every image and 3D prompt is logged here with settings, result and lessons. Lessons applied from `characters/joe/PROMPTS.md`: numbered role per reference, only 2 references (Alto's 3 views leaked into the gorilla), state the neutral pose with "clear gap of open background", say what each view must not show, silhouette differences first.

## Round 1 (2026-12-13): four one-prompt 4-view sheets

Settings for all four: `google:gemini-nano-banana@3`, 2048x768 PNG (one row of 4 quadruped views; each slot ~512 px wide), `thinkingLevel: high`, 1 result, async with own taskUUID.
References: 1 Shard's old chosen concept (ff0455a4-1515-4813-ac8d-c507788a72f8, identity), 2 Joe front view (6379b62d-93a9-4c09-80f8-8f7523684119, quality standard only).

### System prompt

```
You make character design turnaround sheets that a 3D modeller will turn into a game-ready model. House style for this character family: stylised low-poly robot animals built from large flat bevelled facets of opaque smoky charcoal glass (#2B2F36 to #3A404A), semi-glossy, with thin glowing cyan (#4FE3F0) seam lines between some facets that form constellation-like lines with small glowing nodes where they meet, a faint iridescent sheen only on the facet edges, and a smooth, slightly curved, dark glass face plate with a thin glowing cyan rim and two large, soft, rounded glowing cyan eyes. Chunky, friendly, toy-like proportions; clearly a robot, never a real animal. Every edge is softly bevelled, so nothing looks sharp. Always: a plain flat light-grey background, soft even diffuse studio light, no cast shadows, no rim light, no glare or reflections, orthographic eye-level views with no perspective or foreshortening. Never: text, labels, numbers, logos, watermarks, props, ground plane, particles, sparkles in the air, see-through or transparent parts, photoreal fur, fangs, teeth, claws, spikes, narrow or angry eyes, an aggressive pose, or any resemblance to existing characters such as Pokémon or video-game mascots.
```

### Prompt ({VARIANT} = design paragraph below)

```
A character turnaround sheet for a 3D modeller: Shard, a futuristic robot arctic fox, a calm and wise mentor. Image 1 is an earlier concept of Shard: keep her identity from it (a fox built from smoky charcoal glass facets with cyan seams, a dark face plate with big round cyan eyes, tall ears, a big tail), but not its three-quarter camera angle or its thin legs. Image 2 is a robot gorilla from the same family and is the quality standard: match its material finish, facet size, seam thickness, glow brightness and level of detail. Do not copy anything of the gorilla's body, face, ears, fists or colours.

Layout: exactly four full-body views of the same fox in one row, evenly spaced, at the same scale, paws on the same ground line, nothing cropped and nothing overlapping. From left to right: 1, the front view, the fox facing the viewer; 2, the fox's own left side in true profile, with her head pointing at the left edge of the image; 3, the back view, seen from directly behind, with the tail towards the viewer; 4, the fox's own right side in true profile, with her head pointing at the right edge of the image.

The pose is identical in all four views and suits rigging: standing on all four legs in a neutral stance, every leg straight and vertical, paws flat on the ground. There is a clear gap of open background between the two front legs, between the two hind legs and under the belly. The tail is held straight out behind and slightly raised, clear of the legs and body, not curled and not wrapped. The head is level and faces straight forward along the body, the ears are upright. The left and right halves of the body are mirror-symmetric. The legs are sturdy, at least as thick as a quarter of the head's width, so they read clearly at small size.

Fox design: {VARIANT}

What each view shows: the face plate and the eyes appear in the front view and as a sliver at the head's edge in the two side views, never in the back view. The back view shows the back of the head and ears, the rump, the backs of the hind legs and the tail coming towards the viewer. The same fox, with the same proportions, colours and seam layout, in all four views.
```

### 1. Angular crystal (faithful rebuild)
- Task 98908a34-5bcf-4c44-87e8-92d01cd10cd1, image 5238a6fb-71b2-4345-b935-f7089357d2fd, $0.132. `concept/options/1.png`.
- Design: "Angular crystal, the faithful rebuild of image 1: fewer, larger, cleaner-cut facets like a cut gemstone, every edge softly bevelled. A big head, about a third of the body's length, with a short muzzle and a small dark glossy nose below the face plate. Tall pointed ears with glowing cyan insides. A compact body, short sturdy legs with small glowing cyan paw pads, and a large faceted tail as long as the body, ending in a glowing cyan tip. The cyan seams between facets form faint constellation-like lines over the back, flanks and tail."
- Result: 4 consistent views, sides correct (left faces left), face only on front/sides. Clear leg gaps. Legs still on the slim side; tail tip is a big glowing crystal. Thin dark outlines on all edges (cel-style).

### 2. Chunky kit
- Task 91ebac8b-0f90-4e73-b153-47c3470042f3, image f23b8a00-4040-4856-9a77-fb857c1bed9b, $0.120. `concept/options/2.png`.
- Design: "Chunky kit, the cutest option: chibi toy proportions with a very large round head, almost half the body's length, a short round barrel body, short thick stubby legs and big round paws. Large facets with softly rounded edges, like a smooth pebble cut into a few big planes. Big rounded ears, wide at the base, with glowing cyan insides. A short muzzle and a small dark glossy nose below a big face plate. A huge, fat, rounded faceted tail, as big as the body, with a glowing cyan tip. Only a few seam lines, mostly on the tail and the back."
- Result: consistent; bigger head and face plate, fatter tail. NOT chibi enough: body and legs nearly the same as 1, ears still pointed. Seams not reduced.

### 3. Mystic elegant
- Task fe66e1e8-5543-41fe-9782-1395415e3598, image 4c0a7469-6309-4a36-adf2-8021da3fb8ae, $0.133. `concept/options/3.png`.
- Design: "Mystic elegant: the calmest and most graceful option, but still sturdy. A medium-sized head with tall, slim, pointed ears with glowing cyan insides, a slightly longer neck, a deep chest and legs a little longer than the other options but still thick. A short muzzle and a small dark glossy nose below the face plate. A long, sweeping, full faceted tail, longer than the body, whose seams carry the most glow, brightening towards a glowing cyan tip. A small glowing four-point star on the forehead just above the face plate. Seams form flowing constellation lines along the spine into the tail."
- Result: consistent; forehead star landed inside the face plate (it would clash with the runtime face). Longest legs and neck, longest tail. Most seams.

### 4. Ruffed guardian, two-tone
- Task d49fc76c-3eea-4995-af28-bc3c2b55f528, image 0872f9c7-37f2-4c47-bd80-b764f572fdb2, $0.111. `concept/options/4.png`.
- Design: "Ruffed guardian, two-tone like a winter arctic fox: a thick mane-like ruff of larger facets around the neck and upper chest, like a soft collar, in a lighter silver-grey glass, and the same lighter silver-grey on the chest, the tops of the paws and the last third of the tail; the rest of the body is the dark charcoal glass. Rounded ears of medium height with glowing cyan insides. A broad head with a short muzzle and a small dark glossy nose below the face plate. A compact, chunky body, short sturdy legs, glowing cyan paw pads, and a big full tail. Cyan seams outline the ruff and run along the back."
- Result: most distinct silhouette (ruff) and the strongest seam/node pattern, closest to Joe's look. Tail tip silver, not cyan (prompt said silver for the last third). Inconsistency: front view shows the tail swinging out to the fox's left; side views show it straight behind. Ruff has jagged spiky edges, a little sharper than the brief wants.

### Round 1 findings
- 4-view sheets work for a quadruped: 4 of 4 consistent, side views on the right sides, no gorilla features leaked (2 refs only, roles stated).
- "Chibi / almost half the body's length" was underweighted again: variants 1-3 share one body. Numbers alone don't push silhouette; next time pair numbers with comparison ("legs as short as the head is tall").
- Any mark "above the face plate" lands on the plate; put forehead marks "on the top of the head between the ears, clear of the face plate".
- Cost: $0.50 for 4 sheets.

**Picked by Will 2026-12-13: sheet 1 (angular crystal)** -> `concept/chosen.png`.

## Round 2 (2026-12-13): split sheet 1 into four views

`google:gemini-nano-banana@3`, 1536x1536 PNG, default thinking, reference = sheet 1 (5238a6fb-71b2-4345-b935-f7089357d2fd). Prompt (VIEW part varies):

```
Image 1 is a character turnaround sheet with four views of one robot arctic fox: the front view on the far left, her left-side profile second, the back view third and her right-side profile on the far right. Make a single image showing only {VIEW}, on its own. Copy that figure exactly: the same fox, view angle, pose, proportions, facets, seam lines, glow colour and colour placement. Change nothing about the character. {EXTRA} Full body, centred, filling most of the frame with a small even margin, paws near the bottom, nothing cropped. Plain flat light-grey background, soft even light, no cast shadows. Do not show the other three views. No text, labels or borders.
```
- front: "the front view (the far-left figure in image 1), facing the viewer"; extra "The left and right halves are mirror-symmetric."
- left: "her left-side profile (the second figure from the left in image 1), in true profile with her head pointing at the left edge of the image"; extra: full tail incl. glowing tip.
- back: "the back view (the third figure from the left in image 1), seen from directly behind with the tail coming towards the viewer"; extra "The face plate and eyes are not visible from the back."
- right: "her right-side profile (the far-right figure in image 1), in true profile with her head pointing at the right edge of the image".

| view | task | image | cost $ |
|---|---|---|---|
| front | 78c10693-9eab-4980-a7e8-6ad99ec58518 | 51709f86-1f3f-43d2-ae94-d8d7f346eb15 | 0.058 |
| left | 5db84216-3946-42b5-8111-018d37291b84 | 4b29530f-c5c8-477b-a4e5-1d62b66e6683 | 0.061 |
| back | 172916ce-409e-4a55-b2bc-5342ee542ad2 | 2e095318-0765-4c07-b116-33f98e770b4a | 0.064 |
| right | d769023b-fa91-45cf-b934-2ae988b1e180 | cdee7b09-6d1e-4392-81bb-4ee3de8671d5 | 0.069 |

Result: all four near-exact copies of the sheet (views/compare.png).

## Round 3 (2026-12-13): Meshy 7.5

Settings: `meshy:meshy@7.5`, textureModel meshy-n1, **pose none** (quadruped: a-pose/t-pose are humanoid presets), topology triangle, polyCount 25000, remesh true, GLB.

| key | images | task | file | cost $ |
|---|---|---|---|---|
| A m1_meshy75_4v | front, left, back, right | e65700d7-6d62-4366-b7b6-d55452cc23bc | cbe8e4d7 | 1.20 |
| B m3_meshy75_3v | front, left, back | ac8edaa9-5d93-42d0-9759-13a3d9268c5b | e44ce5ff | 1.20 |

Note: `numberResults: 2` on Meshy returned only one model (charged $1.20 once). Ask for variants as separate tasks.

| key | tris | open edges after weld | mirror err % | base lightness | notes |
|---|---|---|---|---|---|
| A | 25,000 | 0 | 0.33 | 0.244 | Faithful shape; a pale stripe down the face plate between the eyes; seams and paw glow fainter. |
| B | 25,000 | 0 | 0.37 | 0.195 | Darker charcoal (closer to brief), brighter ear insides, paw pads and seams; clean face plate. |

Findings: both kept all four legs separate, the tail out behind and the crystal tip. A 4th (right) view didn't improve a symmetric character (same as the Alto bake-off). Renders `inspect/gen/` (`work/render_turn.py` for side and 3/4 views), side by side `inspect/gen/3d_compare.png`.
Spend so far: sheets $0.50, views $0.25, Meshy $2.40; total about $3.15.

## Round 4 (2026-12-13): Will changed the pick -> concept 3 (star) + the ruff of 4 in a darker grey

Will: "go with 3 from the first picture. the one with the star between the eyes but the scruff of 4 in a darker grey". Rounds 2-3 (views and Meshy from sheet 1) are set aside.
Edit of sheet 3 with NB3: refs 1 = sheet 3 (4c0a7469-6309-4a36-adf2-8021da3fb8ae, base), 2 = sheet 4 (0872f9c7-37f2-4c47-bd80-b764f572fdb2, ruff shape only). 2048x768 PNG, thinkingLevel high, no system prompt. Two shades ({SHADE} below).

```
Edit image 1, a four-view character turnaround sheet of a robot arctic fox (front, her left side, back, her right side). Keep everything about image 1 exactly as it is: the layout, the four views, the pose, the body, legs, head, ears, the glowing four-point star between the eyes, the cyan seams, the long glowing tail, the background and the light.

Add one thing in all four views: a thick mane-like ruff around the neck and upper chest, shaped like the ruff in image 2 (image 2 is only a reference for the ruff's shape and placement; copy nothing else from it, not its silver chest, silver paws or silver tail tip). The ruff is made of larger soft-edged glass facets, layered like a soft collar, with rounded tips, not spiky. Its colour is {SHADE}, with the same semi-gloss and faint iridescent edges. Thin glowing cyan seams outline the ruff where it meets the body. In the front view the ruff frames the bottom of the face plate and covers the upper chest; in the side views it sweeps back from the cheeks over the neck and shoulders; in the back view it shows as a collar round the back of the neck below the ears. The same ruff in all four views. Nothing else changes.
```
| key | shade | task | image | cost $ |
|---|---|---|---|---|
| mix_3ruff_a | "a mid-dark grey glass (about #50565F), clearly a little lighter than the charcoal body but much darker than silver" | f106f17e-eb6b-4d83-8b2a-aa8193c15130 | 8a9e93ab-a06e-4c80-bc69-5a969cbf77b0 | 0.092 |
| mix_3ruff_b | "a medium grey glass (about #6A707A), lighter than the charcoal body so it reads as a separate collar but clearly darker than silver" | ee651b13-c447-460f-b507-a476a4da9ec2 | a1f78bb3-49be-4e8d-ad8c-4c13b4b1fd8c | 0.085 |

Result: both kept sheet 3 exactly and added the ruff consistently in all four views; nothing else from sheet 4 leaked. The two shades came out close (B a touch lighter). Ruff tips still a little pointed despite "rounded tips". Edits with a base sheet + a part reference work well and cost less than a new sheet (no system prompt, ~$0.09).

**Picked by Will 2026-12-13: mix A (darker ruff)** -> `concept/chosen.png`. Sheet-1 views and models moved to `views/set1_sheet1/`, `gen/set1_sheet1/`, `inspect/gen/set1_sheet1/`.

## Round 5 (2026-12-13): split mix A into four views

Same split prompt as round 2, with "grey ruff, star" added to the copy list ("The face plate, eyes and star are not visible from the back" for back). Reference = mix A (8a9e93ab-a06e-4c80-bc69-5a969cbf77b0), 1536x1536.

| view | task | image | cost $ |
|---|---|---|---|
| front | 56d7539b-f01d-4c79-8f46-a08a4cbca318 | daa69208-877b-4e03-aeb2-d57b127534d9 | 0.066 |
| left | cf9769f7-f3e4-47a8-9b80-d0110cb2791b | 5478dd85-6c42-4b63-9f9d-bb65c92c5478 | 0.070 |
| back | 9bf97d06-dd73-499d-bb18-44b2bbb43d84 | 8ce251c0-874f-405b-a9d1-da2a5b200652 | 0.075 |
| right | f10c75e7-d841-4ebc-aee2-e042b881e62f | e050ef48-6673-4940-95f9-ca89d0200f63 | 0.070 |

Result: faithful copies (front looks very slightly from above).

## Round 6 (2026-12-13): Meshy 7.5 from mix A views

Same settings as round 3 (meshy-n1, pose none, triangle, 25000, remesh).

| key | images | task | file | cost $ | tris | open edges after weld | mirror err % | lightness |
|---|---|---|---|---|---|---|---|---|
| r1_meshy75_3v | front, left, back | 3a290c05-5d90-460f-a859-f8f86b1e522a | 257eb742 | 1.20 | 25,000 | 0 | 0.37 | 0.258 |
| r2_meshy75_4v | front, left, back, right | 29889e17-d683-4543-9ba8-60c060f618a7 | ace7e1a2 | 1.20 | 24,990 | 112 | 0.35 | 0.250 |

Notes: both kept the ruff, the star on the plate, constellation seams, ear and paw glow and the crystal tail tip. r1: closed mesh, star and ruff crisper. r2: 112 open edges remain after the weld (small holes to fill), otherwise near-identical. The 4-view run took ~5 min vs ~1 min for 3 views. Third time a 4th view added nothing for a symmetric character.
Total spend so far: about $6.20.

**Will 2026-12-13: neither r1 nor r2** ("these do not look very close to ... A darker ruff").

### Diagnosis (orthographic renders against the views, `inspect/gen/3d_compare_v2.png`)
- My earlier comparison renders were small perspective shots in dim light, which hid detail; now `work/render_ortho.py` (ortho front/left/back/right, 1024 px, framed tight) is used for comparisons.
- Real drift, the same in every Meshy run: the head is ~20% smaller relative to the body (concept head = ~47% of standing height, model ~40%); the body is leaner and shallower, legs thinner; the neck is lower and the head more forward; the ruff is smaller and flatter; height-to-length 0.76 vs 0.89 in the concept. The texture (star, seams, ruff colour, glow) is faithful. The concept's dark ink outlines can't exist on a 3D model.

## Round 7 (2026-12-13): Meshy with imageEnhancement off

Same as round 6 (3 views), plus `imageEnhancement: false` ("set to false to preserve the exact appearance of the input").

| key | task | file | cost $ | open edges | mirror % | lightness |
|---|---|---|---|---|---|---|
| e1_meshy75_3v_noenh (C) | 9cdc2fe7-4c64-4d90-b7ef-81c31d0d1b14 | d16d30e5 | 1.20 | 0 | 0.33 | 0.251 |
| e2_meshy75_3v_noenh (D) | b96b3806-235f-4d9a-8469-1f1f970cd3f5 | 89c1c01d | 1.20 | 0 | 0.41 | 0.219 |

Result: no real change in proportions; the drift is Meshy's own shape prior, not the image enhancement. Lesson: Meshy 7.5 slims and lengthens a stylised quadruped (big head, chunky body) toward a realistic fox; fix proportions in Blender or try another generator.
Test: `work/head_scale_test.py` (head x1.2 with a smooth falloff into the neck) on C -> `inspect/gen/head_test.png`: clearly closer to the concept.
Total spend: about $8.60.

**Picked by Will 2026-12-13: D (e2_meshy75_3v_noenh), as generated** (he first said "the bottom one", then clarified D) -> `work/v1.glb`.
