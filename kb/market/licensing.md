---
name: Licensing for AI-assisted 3D models
description: Marketplace AI rules, output ownership (Google, Runware, Meshy) and copyright; read before selling
---
# Licensing and AI rules (researched 2026-12-13; not legal advice)

## Who owns the outputs
- **Google / Gemini API**: Google does not claim ownership of generated content and allows commercial use. [C terms.law summary of the Gemini API terms; the official terms page was not read in full; re-check at ai.google.dev/gemini-api/terms]
- **Runware**: "All content generated through our API is owned by you"; commercial use depends on each model's licence, which is your responsibility. [V Runware help]
- **Meshy**: paid plans keep full private ownership; free plans get CC BY 4.0. [V Meshy help] Open question: Meshy through Runware is billed by Runware; Meshy's page does not mention API partners. Runware's terms say we own outputs, but ask Runware or Meshy before selling at scale. [I]
- Every NB3 image carries SynthID and C2PA Content Credentials. [V] The 3D model itself does not carry them, but concept art in store pages does.

## Copyright
- US Copyright Office, Part 2 report (2025-01-29): purely AI-generated material is not copyrightable; prompts alone are not enough; human selection, arrangement and modification can be protected, and AI-assisted works are not barred. [V copyright.gov]
- Practical meaning [I]: the raw Meshy mesh and NB3 concepts are likely not ours to protect, but our hand work (cleanup, rig, animations, face system, the arrangement of a pack) may be. Keep the human work substantial and documented (PROMPTS.md and NOTES.md already record it). Others could copy a raw generation freely; they cannot easily copy a finished, rigged, animated pack.

## Marketplace rules
- **Fab (Epic)**: products made with generative AI must be marked "Created with AI" at publishing; mislabelling violates the terms and leads to removal; Fab may mark products itself; shoppers can hide AI products. A seller with 41,000 AI assets was removed (May 2025). [V Epic forum announcement, V fab.com AI page]
- **Booth (pixiv)**: AI guidelines since May 2023, tightened July 2025: no products imitating specific artists or works, no mass listings of near-identical items, no ban evasion; penalties up to shop hiding and account suspension. [C GameBusiness.jp, in Japanese]. Disclosure rules not confirmed; check Booth's own guideline page before listing.
- **Cubebrush** banned AI content entirely (May 2025). [C CG Channel]
- **CGTrader** runs its own AI generator and has AI terms; check before listing. **TurboSquid**: policy not verified.
- **itch.io**: not researched yet; check its asset rules.

## House rules for anything we sell [I]
1. Always tick the AI disclosure box where one exists, and say in the description which steps were AI (concept, base mesh) and which were by hand (cleanup, rig, clips, face).
2. No references to existing characters or artists in prompts; keep the "no resemblance to existing characters" line in every system prompt (it is already in ours). Search grounding off.
3. Keep every prompt and run (this log) as a provenance record.
4. Meshy on a paid plan, or confirm the Runware route's ownership in writing, before the first sale.
