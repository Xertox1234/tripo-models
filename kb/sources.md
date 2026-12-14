---
name: Sources
description: Every source the KB cites, with the date read and its trust level
---
# Sources (read 2026-12-13 unless noted)

## Official: Google / DeepMind [V]
- Google blog, "Nano Banana 3 brings precise creative control to your images" (2026-12-08): https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
- DeepMind model card, Nano Banana 3 (2026-12-08): https://deepmind.google/models/model-cards/nano-banana-3/
- Google Cloud blog, "Dev's guide to Nano Banana 3" (suggested by Will): https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3 . Layer decomposition example, transparency, masks, svg_layering, upscale code.
- Google Cloud docs, Develop with Gemini Nano Banana 3: https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3 (model id, global endpoint only, 14 refs, tasks). Only partly readable by fetch.
- Gemini API image generation docs: https://ai.google.dev/gemini-api/docs/image-generation (the cached copy did not yet cover NB3).

## Official: Runware [V]
- Live model schema and details for `google:gemini-nano-banana@3` (Runware MCP, 2026-12-13).
- NB3 guides: https://runware.ai/docs/models/google-gemini-nano-banana-3/guides/ + `prompting`, `layer-decomposition`, `transparent-backgrounds`, `subject-consistency`, `multi-reference-composition`, `masked-edits` (also `text-and-layouts`, `editing-images`, `upscaling-images`, `removing-backgrounds`, `grounded-generation`, `svg-output`, not yet summarised).
- Runware help, commercial use: https://help.runware.ai/articles/6787013685-can-i-use-the-generated-content-for-commercial-purposes

## Official: Meshy on Runware [V]
- Live model schema and details for `meshy:meshy@7.5` (Runware MCP, 2026-12-13).
- Meshy 7.5 guides (suggested by Will): https://runware.ai/docs/models/meshy-7-5/guides

## Our own records [T]
- tripo-models CLAUDE.md and .claude/skills (new-character, inspect-character, slim-and-export), characters/joe and characters/shard2 NOTES.md, STATUS.md, PROMPTS.md, characters/bakeoff RESULTS.md (rounds 1 and 2), learning_studio PRs #164 (Joe) and #169 (Shard rebuild). Source of the blender/, rigging/, export/, qa/ and tripo/ notes.

## Game standards and engines [V unless marked]
- Fab asset file format and structure requirements: https://dev.epicgames.com/documentation/en-us/fab/asset-file-format-and-structure-requirements-in-fab
- Unreal 5.9: auto retargeting https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-retargeting-in-unreal-engine ; skeletal mesh LODs https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-lods-in-unreal-engine ; skeletal mesh rendering paths https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine
- Unity 6 configuring the Avatar: https://docs.unity.com/en-us/engine/6000.7/manual/assets-and-media/asset-types/models/importing/configuringthe-avatar
- Godot retargeting 3D skeletons (page exists, details not extracted): https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html
- Apple ARKit BlendShapeLocation (52 names): https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation
- Android geometry optimisation: https://developer.android.com/games/optimize/geometry
- CGTrader polygon count help: https://help.cgtrader.com/hc/en-us/articles/360015142757
- Adobe Mixamo rigging help: https://helpx.adobe.com/creative-cloud/help/mixamo-rigging-animation.html

## Blender add-ons (store pages, 2026-12-13)
- Auto-Rig Pro https://superhivemarket.com/products/auto-rig-pro/faq ; Faceit https://superhivemarket.com/products/faceit ; SimpleBake https://superhivemarket.com/products/simplebake---simple-pbr-and-other-baking-in-blender-2 ; UVPackmaster 4 https://superhivemarket.com/products/uvpackmaster/ ; RetopoFlow 4 https://superhivemarket.com/products/retopoflow ; Zen UV https://www.artstation.com/marketplace/p/A33Ga/zen-uv-for-blender [V]
- Installed add-ons, read 2026-12-13 for `blender/addon-guide.md`: each add-on's code, manifest and README under `~/Library/Application Support/Blender/5.3/` [V]; ANOMALY https://superhivemarket.com/products/anomaly-volumetric-light-phenomena ; Signage https://superhivemarket.com/products/signage ; ND docs https://docs.nd.hugemenace.co/ (JavaScript-rendered, not read) ; Fabric Simulation tutorial https://www.youtube.com/watch?v=yJmOP-DjGSM (frames and chapters via yt-dlp) [V]
- AI-friendly add-on candidates, read 2026-12-13: https://superhivemarket.com/products/voxel-heat-diffuse-skinning (script API section) ; https://superhivemarket.com/products/rigmend ; https://superhivemarket.com/products/weightmend ; https://superhivemarket.com/products/weightfix ; https://superhivemarket.com/products/atlas-bake ; https://johndelta.github.io/atlas_bake_documentation/ ; https://superhivemarket.com/products/batch-texture-baking-addon ; https://superhivemarket.com/products/uvpackmaster/ [V]. extensions.blender.org returned 403 to automated fetches; its JSON API https://extensions.blender.org/api/v1/extensions/ worked, and 17 extension archives were downloaded, hash-checked and read [V code]. ND docs as Markdown: https://docs.nd.hugemenace.co/_sidebar.md and pages such as /booleans/difference.md [V]. SimpleBake scripting gist https://gist.github.com/d-eisenga/575eb8d5b02cc274ae692b6425b3f328 [C]. UltiBake API (docs site now 404, search-cached) https://ultikynnys.github.io/UltiBake/documentation [C]. Decal Beast https://superhivemarket.com/products/decal-beast-v2/docs , https://balaanimationstudios.gumroad.com/l/DecalBeast ; Fluffy Maker https://superhivemarket.com/products/fluffy-maker , https://blendermarket.com/products/fluffy-maker/ratings ; Lazy Select https://superhivemarket.com/products/lazy-select/ratings [C search summaries].
- Add-on round-ups [C]: https://app.cinevva.com/guides/best-blender-addons-game-developers ; https://www.strayspark.studio/blog/top-blender-addons-game-developers-2026

## Community and press [C]
- OpenArt, Nano Banana 3 prompt guide (suggested by Will): https://openart.ai/blog/nano-banana-3-prompt-guide/ . Sentence prompts, labelled parts, hex colours, positive phrasing, one change per edit; mentions depth/normal/segmentation outputs.
- Atlabs, Ultimate Nano Banana 3 prompting guide (suggested by Will): https://www.atlabs.ai/fr/blog/ultimate-nano-banana-3-prompting-guide-2027 . Formula subject/setting/light/camera/details/mood; hex colours; quote text; 2 to 3 key details; layers for background/objects/text.
- Overchat, NB3 layers tested: https://overchat.ai/ai-hub/nano-banana-3-layers
- CodingCatDev on dev.to, NB3 in practice: https://dev.to/codingcatdev/nano-banana-3-in-practice-layer-decomposition-editable-svgs-hard-masks-and-8k-on-the-gemini-2o1k
- agentspulse, NB3 benchmarks and limits: https://agentspulse.github.io/tutorials/nano-banana-3-benchmarks/
- fal.ai NB3 dense perception listing: https://fal.ai/models/google/nano-banana-3/dense-perception/llms.txt
- 9to5Google launch article: https://9to5google.com/2026/12/08/nano-banana-3-launch/ ; TechSpot: https://www.techspot.com/news/114883-google-launches-nano-banana-3-layers-transparent-png.html
- Older lessons came from vidguy.ai, nerdbot.com and Awesome-Nano-Banana-3 (see characters/joe/PROMPTS.md).

## Papers
- Vision Banana, arXiv 2604.20329: https://arxiv.org/html/2604.20329 [V]
- Qwen-Image-Layered, arXiv 2512.15603: https://arxiv.org/abs/2512.15603 [listing]
- StdGEN, arXiv 2411.05738: https://arxiv.org/pdf/2411.05738 [V]
- Rotate Your Character, arXiv 2601.05722: https://arxiv.org/html/2601.05722 [V]

## Market and licensing
- 404 Media, AI 3D models flood market (2026-08-12): https://404media.co/ai-generated-3d-models-flood-market-but-almost-no-one-is-buying-them [C]
- VRCFinder June 2026 avatar report: https://vrcfinder.net/en/blog/monthly-report/june-2026-avatar-picks/ [C]
- Fab AI info page: https://www.fab.com/o/ai-info [V]; Epic forum, Update on products generated with AI (2025-05-22): https://forums.unrealengine.com/t/update-on-products-generated-with-ai/2523501 [V]
- Booth AI enforcement, GameBusiness.jp (2025-07-18): https://www.gamebusiness.jp/article/2025/07/18/24681.html [C]
- Cubebrush ban, CG Channel (2025-05-19): https://www.cgchannel.com/2025/05/cubebrush-bans-ai-generated-content-from-its-online-marketplace/ [C]
- US Copyright Office, AI report Part 2 (2025-01-29): https://copyright.gov/newsnet/2025/1060.html [V]
- Meshy ownership: https://help.meshy.ai/en/articles/10137554-what-is-the-ownership-of-the-generated-models [V]
- Gemini terms summary: https://www.terms.law/ai-output-rights/gemini/ [C]

## Market research (game assets, 2026-12-13)
- CGTrader 3D market trends (Jun 2025-May 2026): https://www.cgtrader.com/discover/3d-market-trends [V]
- CGTrader top searches: https://www.cgtrader.com/discover/3d-models-top-searches [V]
- CGTrader payout update 2026-09-15: https://help.cgtrader.com/hc/en-us/articles/50374021634833-Payout-Rate-Update-September-15-2026-FAQ [V]
- Fab 2025 year in review: https://www.unrealengine.com/news/fab-2025-year-in-review [V]
- Unity top paid assets: https://assetstore.unity.com/top-assets/top-paid [V]; Top 100 paid Unity assets (Aug 2026): https://dizzymedia.net/top-100-paid-unity-assets/ [C]
- Unity reviews: Robin low poly https://assetstore.unity.com/packages/3d/characters/humanoids/robin-low-poly-character-126392/reviews ; POLYGON Fantasy Rivals https://assetstore.unity.com/packages/3d/characters/humanoids/fantasy/polygon-fantasy-rivals-pack-art-by-synty-118399/reviews [V]
- Unity robot packs: https://assetstore.unity.com/packages/3d/characters/robots/robots-ultimate-pack-01-cute-series-205261 ; https://assetstore.unity.com/packages/3d/characters/robots/fully-animated-low-poly-modular-robots-stylized-sci-fi-character-312388 [V]
- Unity AI content policy (legacy): https://unity.com/legal/asset-store-content-transparency-legacy ; current: https://unity.com/legal/asset-store-content-transparency (not read) [V]
- itch.io top sellers, low poly + animation: https://itch.io/game-assets/top-sellers/15-dollars-or-less/tag-animation/tag-low-poly ; 3D models: https://itch.io/game-assets/top-sellers/tag-3d/tag-models [V]
- KayKit Adventurers: https://kaylousberg.itch.io/kaykit-adventurers [V]
- Sketchfab, 5 popular types of assets that sell (2020): https://sketchfab.com/blogs/community/5-popular-types-of-3d-assets-that-sell/ [V]
- BOOTH 3D model white paper 2026 press release: https://koubo.jp/press-release/prtimes/c35885_r460 [V]; GameBusiness.jp: https://www.gamebusiness.jp/article/2026/02/07/26157.html [C]; Impress Watch (2024 data): https://www.watch.impress.co.jp/docs/news/1664212.html [C]
- StraySpark, sustainable income from UE5 assets: https://www.strayspark.studio/blog/building-sustainable-income-ue5-assets [C, seller's blog]
- Synty joins Unity: https://unity.com/blog/synty-studios-acquisition [V]

## Mascot chatbots (2026-12-13)
- Mascotbot: https://mascot.bot/ [V vendor]
- Aileo: https://www.aileo.co/en/ [V vendor]
- SitePal pricing post (June 2026): https://www.sitepal.com/blog/?p=577 [V vendor]
- Real-time avatar API pricing compared: https://talking-avatar.dev/compare/avatar-api-pricing [C, a competitor's site]
- Synthesia, best interactive avatar platforms: https://www.synthesia.io/post/best-interactive-ai-avatar-platforms [C]
- Avatar platforms 2026, who's alive: https://avatarsdk.com/blog/2026/08/31/avatar-platforms-2026-whos-alive-whos-gone/ [C, a competitor]
- TalkingHead README: https://unpkg.com/@met4citizen/talkinghead@1.7.0/README.md [V]
- Custom mascot animation cost: https://dev.to/uianimation/how-much-does-custom-mascot-animation-cost-4c64 [C]
- GPT realtime mini pricing: https://www.eesel.ai/en/blog/gpt-realtime-mini-pricing [C]
- Learning Studio tutor code: ~/projects/learning_studio/frontend/src/components/tutor (read 2026-12-13) [T]

