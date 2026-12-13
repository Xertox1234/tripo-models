# Gorilla (working name): prompts log

Every image prompt for this character, with its settings, result and notes, so prompts can be improved over time. Newest round at the bottom. Model research notes first.

## Research: Nano Banana 3 (google:gemini-nano-banana@3), read 2026-12-13

- Runware guides: prompting, subject consistency, multi-reference composition (https://runware.ai/docs/models/google-gemini-nano-banana-3/guides/prompting and the sibling pages). Community: vidguy.ai 'Nano Banana 3 Prompting Guide for Games', nerdbot.com turnaround article (promotional, unverified), Awesome-Nano-Banana-3 on GitHub.
- Open with the deliverable and its use ("a turnaround sheet for a 3D modeller"), then subject, framing, light. Write sentences, not keyword lists.
- No negative-prompt field. Put exclusions in the prompt, and rules that apply to every image in `settings.systemPrompt` (house style, light, what never appears).
- References arrive unlabeled. Their order in `inputs.referenceImages` is their number: say "image 1", "images 1 to 3" and give each one a role. To borrow style only, say so and say what not to copy. Up to 14 references (10 object, 4 character).
- Counts and positions: say "exactly three", name each slot (left, middle, right), same scale, feet on one ground line. Use `thinkingLevel: high` for layouts and counted items; record the level used.
- Say what each view must NOT show ("the chest core is not visible from the back"); this stops features being copied onto every view.
- A reference "carries only the side it shows": hidden sides get invented. The official consistency workflow makes separate views and feeds each back as a reference; no official source tests one-prompt multi-view sheets. Community guides do use them (3-view front/side/back sheets) and treat the sheet as the anchor for later images.
- Known issues: left/right mix-ups, pose carried over from a reference, asymmetric details mirroring after several edits, small details blurring at 1K.
- Sizes: width and height from 512 to 2048 are generated exactly; otherwise one of 14 ratios at 1K/2K/4K/8K. `task: upscale` takes an image to 2K/4K/8K keeping its layout.
- Price seen: $0.11 to $0.13 per 2048x1024 sheet with 4 references and high thinking (list price $0.0504 at 2K plus input images and thinking tokens).

## Round 1 (2026-12-13): four one-prompt turnaround sheets

Settings for all four: model `google:gemini-nano-banana@3`, 2048x1024 PNG, `thinkingLevel: high`, one result each, async with own taskUUID.
References (in order): 1 Alto chosen concept front (35b6fd52-d473-4e6d-b1d2-a5a21b2764b7), 2 Alto left view (6b30df83-4441-4c06-90b1-a4d0066e00fa), 3 Alto back view (80fbea08-e194-4cf2-896c-af672a9917bd), 4 Shard chosen concept (ff0455a4-1515-4813-ac8d-c507788a72f8). Runware image UUIDs passed directly, no upload needed.

### System prompt (shared)

```
You make character design turnaround sheets that a 3D modeller will turn into a game-ready model. House style for this character family: stylised low-poly robot animals built from large flat bevelled facets of opaque smoky charcoal glass (#2B2F36 to #3A404A), semi-glossy, with thin glowing seam lines that form constellation-like lines with small glowing nodes where they meet, a faint iridescent sheen only on the facet edges, and a smooth, flat, dark glass face plate with a thin glowing rim and two large, soft, rounded glowing eyes. Chunky, friendly, toy-like proportions; clearly a robot, never a real animal. Always: a plain flat light-grey background, soft even diffuse studio light, no cast shadows, no rim light, no glare or reflections, orthographic eye-level views with no perspective or foreshortening. Never: text, labels, numbers, logos, watermarks, props, particles, see-through parts, photoreal fur, fangs, claws, spikes, narrow or angry eyes, an aggressive pose, or any resemblance to existing characters such as Winston from Overwatch, Donkey Kong or King Kong.
```

### Prompt (shared, {variant} = the design paragraph below)

```
A character turnaround sheet of a new character for a 3D modeller: a futuristic robot gorilla from the same family as the robot bear in images 1 to 3 and the robot fox in image 4. Images 1, 2 and 3 show the bear from the front, from its left side and from the back: match their framing, lighting, material, facet size, glow treatment and level of detail. Image 4 shows the fox: use it only for the style. Do not copy the bear's or the fox's body, ears, face or colours.

Layout: exactly three full-body views of the same gorilla in one row, evenly spaced, at the same height and scale, feet on the same ground line, nothing cropped and nothing overlapping. Left: the front view. Middle: the gorilla's own left side in true profile, so it faces the left edge of the image. Right: the back view. The pose is identical in all three views: standing upright on two legs in a neutral A-pose, arms hanging out and down about 30 degrees and clear of the body, hands in relaxed closed mitten fists, legs slightly apart and straight, feet flat, head facing straight forward. The left and right halves of the body are mirror-symmetric.

Gorilla design: {variant}

What each view shows: the face plate, the eyes and any chest detail appear only in the front and side views, never in the back view. The back view shows the back of the head, the silverback area and the backs of the arms and legs. The same gorilla, with the same proportions, colours and seam layout, in all three views.
```

### 1. gentle giant, silver glow

- Task 98031e00-ebe6-406d-b506-4f7db34410ef, image 8c0851b7-35ab-4f1f-ad3f-3a2d05557022, cost $0.131. File: `concept/options/1.png`.
- Design paragraph: "A broad, gentle giant: a huge rounded barrel chest and belly, very long thick arms whose fists hang just below the knees, short sturdy slightly bowed legs, and a big rounded head that sits low between high shoulders. A heavy rounded brow ridge forms the top edge of the face plate. Below the plate, a short broad muzzle with two small dark nostrils. Small round ears low on the sides of the head. Glow colour: a pale silver-white (#E6ECFF) on the seam lines, the face-plate rim, the eyes, the palm and sole pads and the ear insides. Silverback: a saddle of lighter silver-grey facets across the lower back, outlined by a glowing seam."
- Result: Consistent across all three views; side faces left as asked; the silverback saddle reads well on the back. Problems: a hexagonal chest core appeared although this variant didn't ask for one (copied from Alto, image 1). Arms hang almost straight down, nearly touching the body, not the requested 30-degree A-pose. Fists are half-open. Glow is pale silver-white, which reads as plain white seams.

### 2. angular crystal crest, emerald glow

- Task 919b6eaa-b917-4d31-99a8-911270b5fac5, image 9ce9c6be-1814-4a3a-98f4-203e8d153bde, cost $0.119. File: `concept/options/2.png`.
- Design paragraph: "An angular crystal gorilla, the closest in spirit to the fox: fewer, larger, cleaner-cut facets like a cut gemstone, with every edge softly bevelled so nothing is sharp. A tall faceted crest on top of the head, a strong angular brow over the face plate, a V-shaped torso with broad faceted shoulders and a narrower waist, long arms with big faceted forearms and fists, and shorter legs. Below the plate, a short muzzle with two small dark nostrils. Small ears tucked against the sides of the head. Glow colour: emerald green (#3DFFA0) on the seam lines, the edge of the crest, the face-plate rim, the eyes and the knuckle pads. Silverback: the facets of the upper back and shoulders are a lighter silver-grey, crossed by green seams."
- Result: Consistent views; emerald glow reads clearly. Problems: the crest is small, and the 'angular crystal / V-shaped torso' variant came out close to 1 and 3 in body shape; it borrowed Alto's wrist and ankle bands and added knee hexagons without being asked. Arms close to the body. Glowing knuckle pads came out as fingertip dots.

### 3. sturdy coach with chest core, magenta glow

- Task d3773882-61e2-4bc5-964b-b0eb1aa9efca, image 9280a2a1-eb13-406a-925a-ec52d336401b, cost $0.127. File: `concept/options/3.png`.
- Design paragraph: "A sturdy, grounded gorilla built like the bear: a broad body widest at the chest, thick forearms bigger than the upper arms, big mitten fists with glowing knuckle pads, and short thick legs. One glowing hexagonal core panel in the centre of the chest, one glowing band around each wrist and each ankle, and only a few thin seam lines elsewhere. A rounded head with a soft brow ridge above the face plate, a short broad muzzle with two small dark nostrils below it, and small round ears. Glow colour: magenta pink (#FF6FD8). Silverback: a lighter silver-grey back panel shaped like a broad shield, edged with a thin glowing seam; the chest core does not show on the back."
- Result: Best match to its prompt: hex chest core, wrist and ankle bands, shield-shaped silverback panel, chest core hidden on the back. Side view shows a glimpse of the chest core (allowed). Problems: arms close to the body; the knuckle pads came out as fingertip dots; the body is near-identical to 1 and 2.

### 4. chibi cub, electric blue glow

- Task 7b7b06f7-71d3-4bf3-92d9-690ebe6eb3cb, image 3cdfc03b-5b66-4559-aa00-98318a7be51c, cost $0.108. File: `concept/options/4.png`.
- Design paragraph: "A young, cute gorilla with chibi toy proportions: a very large round head, about a third of the total height, a compact pear-shaped body, short stubby legs, and arms that are long for the body but soft and rounded, ending in big round mitten fists. Large facets with softly rounded edges, for a gentle, huggable look. A big face plate covering most of the front of the head, a short rounded brow above it and a small muzzle with two dark nostrils below it. Small round ears. Glow colour: electric blue (#5A7BFF) on a few seam lines, the face-plate rim, the eyes, the palm pads and one small round glowing light in the centre of the chest. Silverback: a lighter silver-grey patch on the lower back with a thin glowing edge."
- Result: Clearly different from the others: big head, rounder body, cuter. Consistent views; added a small round chest light as asked; the silverback patch shows on the back. Problems: the head is big but not a full third of the height; arms close to the body; electric blue is close to Shard's cyan.

### Round 1 findings

- One-prompt sheets worked 4 out of 4: three views in a row, same character, same scale, side view on the correct side (facing left), back invented sensibly, no text or labels. This answers whether one prompt can give all the angles: yes for concept sheets.
- Alto's details leaked in: chest hexagons, wrist and ankle bands and knee plates appeared where not asked. Alto's three views (images 1 to 3) pull harder than the words. Next time: pass only Shard + one Alto image as style, or list "no chest core, no bands" in variants that shouldn't have them.
- The A-pose was ignored: gorilla arms hang straight and close to the body in every sheet. Bad for rigging and for 3D (arm and torso can fuse). Next time: "a clear gap of open background between each arm and the body", "arms angled 35 degrees outward like a T-pose lowered halfway"; or give a pose reference image.
- Variety was smaller than intended: 1, 2 and 3 share one body; the colour does most of the differing. Next time: put the silhouette difference first and in numbers ("head is one third of the height", "arms reach the ankles").
- "Knuckle pads" became fingertip dots; "mitten fists" became half-open hands. Next time: "closed round fists with no separate fingers".
- Each view in a 2048x1024 sheet is about 680x1024 px. Before 3D: crop each view and upscale it (`task: upscale` to 2K) or regenerate the chosen sheet at 4K.

## Round 2 (2026-12-13): split each sheet into single views, then 3D

Why split with Nano Banana 3 and not crop: Meshy (and Rodin) refuse images uploaded from the Mac through media_storage, but accept images made on Runware. So each view was regenerated alone from its sheet. Check of 1-front against the sheet crop: a near-exact copy. All 12 looked faithful at a glance (side views face left, chest cores only on the front).

Settings: `google:gemini-nano-banana@3`, 1536x1536 PNG, default thinking (medium), reference = the sheet (image 1). About $0.06 each, $0.73 for 12.

### Split prompt ({VIEW} = one of the three phrases below)

```
Image 1 is a character turnaround sheet with three views of one robot gorilla: the front view on the left, its left-side profile in the middle and the back view on the right. Make a single image showing only {VIEW}, on its own. Copy that figure exactly: the same gorilla, view angle, pose, proportions, facets, seam lines, glow colour and colour placement. Change nothing about the character. Full body, centred, filling most of the frame with a small even margin, feet near the bottom, nothing cropped. Plain flat light-grey background, soft even light, no cast shadows. Do not show the other two views. No text, labels or borders.
```

- front: "the front view (the left figure in image 1), facing the viewer"
- left: "the left-side profile (the middle figure in image 1), in true profile facing the left edge of the image"
- back: "the back view (the right figure in image 1), seen from directly behind"

| view | task | image | cost $ | file |
|---|---|---|---|---|
| 1_front | 5775e847-828a-401b-aa22-7980fb75a933 | 6379b62d-93a9-4c09-80f8-8f7523684119 | 0.059 | views/1/front.png |
| 1_left | 64d75de9-de97-4ed1-a527-c21cbce5daba | cfcc931e-e675-4898-b6d7-1050ab4abf25 | 0.063 | views/1/left.png |
| 1_back | c4dba5f2-5668-44e2-b05d-468a70c60039 | c312d985-87df-46f1-84aa-bd3af2243023 | 0.063 | views/1/back.png |
| 2_front | 084eb407-cbdb-46d5-8ecb-b84e93a48244 | d2c6f2a9-69a2-4b95-af3d-97543c9459c1 | 0.061 | views/2/front.png |
| 2_left | 061f2ecc-8271-4593-a137-fda6abbe2686 | 996d072b-c59c-4862-bf74-1c49b096eedf | 0.058 | views/2/left.png |
| 2_back | 7a386476-6b23-4274-bf5c-01137ed43a96 | 60625141-3819-4c3a-8a8d-b3f3d10cb153 | 0.060 | views/2/back.png |
| 3_front | c23b9e86-0b14-45b2-91c3-7e99cad9adc6 | 19017a2c-46b2-4c43-93e5-c6ac34899c70 | 0.060 | views/3/front.png |
| 3_left | ee4e5117-2f36-4874-bf04-f45d183817a1 | 0c8ef7d1-83a6-4613-97b9-922abc8382b3 | 0.065 | views/3/left.png |
| 3_back | 14b8bcee-2a97-4304-b162-02e47f329a48 | 1616345a-7ad1-4cd3-ae29-008fdcc89c69 | 0.063 | views/3/back.png |
| 4_front | e109441b-27b7-4836-8e15-bb372da2bc83 | c6c93411-2d5f-4225-b8bd-c874318e2a62 | 0.061 | views/4/front.png |
| 4_left | b63f7462-796e-49de-b717-2552432e8d72 | dd5d9e8a-5fb9-4a28-b524-fbb958c05428 | 0.059 | views/4/left.png |
| 4_back | 0ff85c14-4125-4640-8aa8-9ccae28474fc | 659c65ad-9bc9-42d8-a72c-de67b25379c2 | 0.059 | views/4/back.png |

### 3D runs

- TRELLIS.2 (`microsoft:trellis-2@4b`): front image only, seed 1874521, resolution 1536, decimationTarget 30000, textureSize 2048 (same as bake-off R1).
- Meshy 7.5 (`meshy:meshy@7.5`): images [front, left, back], textureModel meshy-n1, pose a-pose, topology triangle, polyCount 25000, remesh true, GLB (same as bake-off R3).

| key | model | task | output | cost $ |
|---|---|---|---|---|
| t1 | TRELLIS.2 | f5710592-9a56-4a6e-8755-53cff635dee8 | 42a4c675 | 0.036 |
| t2 | TRELLIS.2 | ee29d3b1-a985-4956-bc36-6e9f6ab4ae75 | dc447e88 | 0.026 |
| t3 | TRELLIS.2 | 2e52c7af-bcd1-4cc9-a979-3e4fb661a9dd | 8e8a820d | 0.043 |
| t4 | TRELLIS.2 | 6a7b6a02-67f5-4e7a-a822-d4973c866e79 | de5d2183 | 0.032 |
| m1 | Meshy 7.5 | 3b002ec7-4692-4e73-bf4b-4426a50897eb | a4dea29a | 1.20 |
| m2 | Meshy 7.5 | 5cc63e06-2ee7-462a-9911-6866c0116d1b | 283d5f13 | 1.20 |
| m3 | Meshy 7.5 | 6346da15-715d-4f2d-a33f-2c6c2410b392 | 1ab2eae2 | 1.20 |
| m4 | Meshy 7.5 | 15924676-b572-4d4a-ba0a-8546253747b5 | 59f88563 | 1.20 |

Raw files: `gen/<key>_*.glb` (never edited). Standardised copies and renders: `inspect/gen/`.
### Round 2 results (renders: `inspect/gen/`, side by side: `3d_compare.png`)

| key | tris | open edges after weld | mirror err % | base lightness | notes |
|---|---|---|---|---|---|
| t1 | 29,273 | 1,086 | 0.49 | 0.248 | Shape fine, glow seams gone, back invented. |
| t2 | 29,566 | 589 | 0.41 | 0.221 | Green eyes kept, seams faint, back invented. |
| t3 | 27,692 | 2,147 | 0.55 | 0.230 | Muddiest: dark smears, chest core a small orange dot. |
| t4 | 28,946 | 178 | 0.45 | 0.311 | Washed-out grey, little glow. |
| m1 | 25,000 | 0 | 6.12 | 0.250 | Seams front and back, arms put into a wide A-pose by Meshy (good for rigging); left/right differ a little. |
| m2 | 25,000 | 0 | 1.00 | 0.236 | Seams front and back, arms still close to the body. |
| m3 | 25,000 | 0 | 0.34 | 0.196 | Closest to its concept: chest core, bands, shield back panel, wide A-pose. |
| m4 | 25,000 | 0 | 0.30 | 0.191 | Cute face and chest light kept, arms close to the body. |

Findings: same as the Alto bake-off. TRELLIS.2 (one image) gets the silhouette but loses the glow lines and invents the back; Meshy 7.5 N1 with 3 views keeps the design on all sides with a clean, closed mesh. Meshy's `pose: a-pose` moved the arms out on 1 and 3 but not on 2 and 4. All Meshy files are about 2 MB after standardising; they need the slim/optimize stage to get under 1 MB.
Spend round 2: views $0.73, TRELLIS.2 $0.14, Meshy $4.80; total about $5.67.
