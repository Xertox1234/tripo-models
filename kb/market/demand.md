---
name: Market demand for 3D characters
description: What sells on Fab, CGTrader, itch.io, Booth/VRChat and what buyers expect; read before choosing a product
---
# What sells (researched 2026-12-13)

## The headline
- **AI-made 3D models mostly don't sell.** CGTrader (June 2025 to May 2026): about 1 in 6 new uploads is AI-generated but only about $1 of every $90 in revenue. Buyers rank quality above price; of buyers who tried AI assets, 20% found them not good enough and 7% used them only after heavy editing. [C 404 Media, Aug 2026, quoting CGTrader data]
- So the edge is not "AI-made" but **finished**: clean topology, rig, clips, face, small file, documentation, all things our Joe pipeline already produces. A raw Meshy output is a commodity anyone can make for $1.20. [I]

## Where and what
- **Booth (VRChat avatars), the strongest niche for stylised characters.** June 2026 snapshot of 40 popular avatars: median price ¥4,750 (~$30), most ¥4,000 to ¥7,000, deluxe tiers and DLC common. Styles: cool (13), dark (9), cute (6); tails (15), long hair, animal ears; 60% standard proportions, 9 chibi. Kemono/animal and fantasy motifs in the top 10. [C VRCFinder]
  - Buyers expect: outfit compatibility (MochiFitter profiles in 16 of 40), hundreds of face shape keys (ARKit/MMD sets), PhysBones, expression menus, toggles, prefab variants, sometimes a Quest version. Poly counts are often high (60k to 150k), but Quest needs far less. [C VRCFinder]
  - Gap vs our pipeline: we make rigid robots with a screen face and no shape keys. A screen-face robot avatar could be a distinctive niche (expressions as textures, no shape keys needed), but VRChat buyers mostly want humanoid bodies with outfits. [I]
- **itch.io game assets.** Top sellers are packs: low-poly rigged and animated characters with a shared style, cheap ($2 to $15), with bundles and sales. Consistent style across a pack is the selling point. [C itch.io listings; the top-seller page itself failed to load, so this is from search listings, not counts]
- **Fab (Unreal/Unity).** Shoppers can filter out AI products, and the label is mandatory (see licensing). Character packs that are game-ready (rig to the UE5 Mannequin, LODs, animations) are the norm. [V Fab; C for the norm]
- **CGTrader / TurboSquid.** Sales down across the board for sellers in 2026 forums; AI listings rank poorly. Low priority for us. [C forum threads]
- **Sketchfab store**: not researched yet.

## What our pipeline fits best [I]
1. **Stylised robot/creature character packs** for indie games and web apps (itch.io first, then Fab with the AI label): 3 to 5 characters in one style, each with the 7 standard clips plus extras, screen-face expressions, under 1 MB GLB, plus FBX. Our tutors are already this.
2. **Web/edu mascots**: three.js-ready GLB with clips and a face texture system is rare in stores and matches what we build for Learning Studio.
3. **VRChat screen-face robot avatars** later, once we add humanoid rigs (VRChat humanoid bones), visemes via face textures and PhysBones.
Avoid: single unrigged statues and raw generations (the flooded, unsold segment).

## Open questions
- Real sales numbers per niche (itch.io top-seller counts, Fab character category). Re-check with a browser.
- Whether a "made with AI" label hurts a finished, hand-cleaned asset as much as a raw one.
