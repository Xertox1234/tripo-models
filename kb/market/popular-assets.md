---
name: Popular game assets and best-fit products
description: What sells on Fab, Unity, CGTrader, itch.io, Sketchfab, Booth; ranked opportunities for our pipeline
---
# Popular game assets (researched 2026-12-13)

Deeper follow-up to `demand.md`. Store pages give few sales numbers; review counts, "top" lists and marketplace reports are the proxies. Tags as elsewhere: [V] official or the store's own data, [C] third party, [I] our reasoning.

## Big picture
- **Supply grows faster than demand.** CGTrader, Jun 2025 to May 2026: unit demand +5.1%, listings +18.5%, average price -9.7%. **Character is the most-demanded CG category** (index 100; exterior 55, interior 39, vehicle 23). Top-rated work (ratings 7-9) takes ~65% of CG revenue. PBR sells through better (18.4% vs 13.2%). Blender is the most-bought format (2x market rate); glTF +25%, Unreal +26%. [V CGTrader market trends]
- **AI assets**: 17.6% of CGTrader uploads (24% in the latest month) but 2.6% of purchases and 1.1% of revenue. Buyers rank quality first; of CG buyers who tried AI, 20% said not good enough, 7% only with heavy editing, 5% works well. [V CGTrader]
- **Fab 2025**: 420k listings, 20k+ publishers, $24M+ paid to creators. Top categories: environments, characters, engine tools, procedural systems, gameplay. Top themes: realistic, fantasy, stylised, medieval, horror. Sales events make up to 50% of a month's revenue; flash sales ~25%. [V Epic]
- **Booth (VRChat)**: 3D model category ¥10.4B in 2025 (+179%), 7.74M orders, 281k buyers, 27.4 orders per buyer. The most-ordered 3D character price band is ¥5,000-6,999 (~$32-45). Outfits and accessories grow with avatar dress-up. [V pixiv white paper via press release; C GameBusiness]
- **Unity top paid list** (Oct 2026): about 30% of the top 100 is art; the art there is Synty POLYGON packs, big animation packs and a few character packs: Low Poly Animated Animals (polyperfect, $100, 149 reviews), Cute Characters Modular Animated Pack ($139, 18 reviews), Human Mega Animations Pack ($130), RPG Animations ($130), Monsters Ultimate Collection Bundle ($800), Medieval Civilians & Soldiers ($180). [V Unity top-paid page; C dizzymedia list]
- **itch.io top sellers** (low poly + animation, ≤$15): of 19 entries, 9 characters (villagers, PSX-style heroes), 5 creatures or monsters (Mixamo-compatible zombies, skeleton warriors, a mimic, alien bugs), 1 robot (mech), 1 animation-only. Retro PSX style is a visible trend. [V itch.io listing, prices not shown]
- **Sketchfab store**: their own advice lists packs (e.g. 5 models $25 vs one $19) and **animated and rigged characters** (cartoon characters, mythical creatures, beasts, humanoids, robots) as sellers to game devs. [V Sketchfab blog, 2020, dated]
- **CGTrader searches** (searches vs models, higher ratio = more crowded): character 5,045 searches / 341k models (68); monster 1,046 / 39k (37); **robot 1,248 / 31k (25)**; rig 1,101 / 9.8k (9); animal 948 / 132k (139). Robots and rigged models are less crowded than characters or animals. [V CGTrader top searches]

## Competition to beat
- **Free and near-free CC0 packs**: KayKit Adventurers (5 rigged, animated characters free; 8 for $7.95+; .blend for $11.95+; FBX and glTF; 4.9 stars from 300 ratings) and Quaternius set the floor on itch.io. [V itch.io] A paid pack must beat them on uniqueness, clip count or polish.
- **Synty** (POLYGON packs, now owned by Unity) dominates stylised low-poly on Unity. Their character packs ship **without animations** (T-pose only), which reviewers complain about. [V Unity reviews; C acquisition news]
- Robot packs exist on Unity (cute series $65, modular animated robots $50, blocky robots) but few have many reviews. [V Unity pages] Low ratings = little proof of demand, but also no dominant seller. [I]

## What buyers complain about [V Unity reviews unless marked]
- Rig problems: a missing chest or spine bone broke controllers and ragdolls; characters stuck in T-pose.
- No animations, or unclear how to make them move.
- Render pipeline: materials need switching for URP; URP-only packs exclude others.
- Proportions off (oversized hands); logos on textures.
- Setup confusion is ~80% of support requests; "if buyers can't figure it out in 10 minutes, they refund" [C StraySpark, a plugin seller].
- AI assets: poor quality, anatomy errors. Unity's policy bans unmarked AI content and AI assets "containing anatomical errors, plagiarism, or lacking customer value" (two-strike rule) [V Unity legacy policy; the current policy page was not read].

## Payouts [V unless marked]
CGTrader 55-80% by trailing 12-month sales from 2026-09-15 (80% at ~$300k). Fab 88% [C knowyourcut]. Unity 70% [C common knowledge, check]. itch.io: seller sets the share (default 90%) [C].

## Ranked opportunities for our pipeline [I]
Our strengths: stylised robots and creatures from NB3 + Meshy 7.5, consistent style across a set, rigged and animated, light files, a screen-face system.

1. **Stylised robot squad pack (indie, Unity + Fab + itch.io).** Robots are searched but less crowded; buyers' top complaints (no animations, bad rigs) are what we fix. *First product:* "5 small stylised robots": shared humanoid-ish skeleton mapped to Unity Humanoid and the UE Mannequin, 12+ clips each (idle, walk, run, jump, attack, hit, die, wave, emote), screen-face expressions as a texture atlas, 3 LODs, 2K PBR, FBX + GLB, tested in Unity URP and Built-in, UE5, Godot 4. Price $24.99-34.99 (itch $12.99). AI label.
2. **Animated enemy creature pack (dungeon or sci-fi critters).** Creatures and monsters are a third of itch's animated top sellers and buyers want gameplay clips. Generic skeleton is fine for creatures. *First product:* 4 critters with idle, walk, run, attack x2, hit, die, spawn; Mixamo-style naming where humanoid. $14.99-24.99.
3. **Web and edu mascots (three.js-ready).** Almost nobody sells GLB characters with clips plus a face system for websites; our tutors are exactly this. Small, unproven market. *First product:* a Joe-style mascot kit: GLB under 1 MB, 10 clips, screen-face expressions, a 50-line three.js loader, on itch.io and Gumroad at $9.99-19.99.
4. **VRChat screen-face robot avatar (Booth, later).** Biggest and fastest-growing market, ¥5,000-6,999 sweet spot, but buyers expect humanoid bodies, outfit fitting, PhysBones, many expressions and a Quest version. A robot whose expressions are face textures sidesteps the shape-key work and stands out. *First product:* one robot avatar with expression menu, PhysBones antennas/tail, PC + Quest, ¥3,000-4,500. Needs the humanoid rig work in `kb/game/`.
5. **Retro PSX-style robot NPCs** (variant of 1). PSX style is trending on itch and hides AI texture flaws at low resolution. Cheap to test with our pipeline (Meshy + texture downscale). $5-10.
Avoid: realistic humans, environments and modular kits (dominant but not our pipeline), single static models, raw generations.

## Open questions
- Real sales of robot packs (only favourite counts seen). Test with one cheap itch.io release before a Fab/Unity launch.
- Whether the AI label hurts a finished, rigged pack as much as a raw model.
- Booth avatar style data (robot or non-human share) is in the white paper charts, not read.

Sources: see `sources.md` > Market research (game assets).
