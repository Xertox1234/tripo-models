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
