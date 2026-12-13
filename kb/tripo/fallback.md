---
name: Tripo fallback
description: When to use Tripo instead of Meshy, and the settings that worked
---
# Tripo: fallback only

Meshy 7.5 N1 is the default (decided by Will 2026-12-13). Use Tripo when:
- **Separate parts are needed**: Tripo's `generate_parts` (Tripo Studio MCP, server `tripo`, Pro plan credits) is the only generator here that returns named parts. Can't be combined with texture or quad. [T memory, CLAUDE.md]
- **Budget, flat-colour designs**: Tripo H3.5 on Runware (`tripo:v3.5@0`), 3 or 4 views, `forwardAxis -y`, `removeLighting true`, faceLimit ~15k, then flat charcoal + glow-mask materials (`characters/bakeoff/work/standardize.py --flat`): $0.50, 0.29 MB, best read at app size in round 1. [T bake-off D/F]
- **Local images**: Tripo accepts images uploaded with Runware `media_storage`; Meshy refuses them. [T bake-off]
- Reduction in Tripo's account: `tripo_remesh_model` (500 to 50k faces, untextured whole models) and `tripo_smart_low_poly_model` (bakes texture, needs part names); ask before spending credits. [skill slim-mesh]

Known facts [T]: Tripo v3.1 raw GLBs face +X (rotate -90 deg about Z via `matrix_world`); `quad=true` forces FBX and a 500 to 10k face limit; H3.5 faces front with `forwardAxis -y`; a mirrored 4th view adds nothing; smartLowPoly left holes and a blurry back.
