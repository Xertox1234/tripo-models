# NB3 sheet prompt A/B test (2026-12-13)

Will asked for the best possible image prompt. Starting point: Orb2's picked sheet (`orb2.r1.sheet1`, template `tpl.sheet4.orb2` + `sys.turnaround.orb2`). One change per run, same design (Classic Orb), same system prompt, thinking `high`, 2048x768 unless noted. Runs `nb3ab.*` in `log/runs.jsonl`; images in `tests/2026-12-13_nb3_prompt_ab/` (gitignored). Spend $0.70.

| Run | Change | Head share of height | Look | Notes |
|---|---|---|---|---|
| orb2.r1.sheet1 | original | 42% | outlined drawing | arms ~30 deg |
| B0 | same prompt again | 42% | outlined drawing | near identical (mean pixel diff 11/255): NB3 is repeatable |
| A | 4K (6122x2624) | same | outlined drawing | 3.4x pixels per view, no quality change, +52% cost |
| B | labelled blocks (TASK / REFERENCES / LAYOUT / PROPORTIONS / POSE / DESIGN / VIEW RULES / LOOK) | 46% | outlined drawing | chest node leaked to a hexagon |
| **C** | **image 1 = a real 3D render** (Meshy model of a family member) | **47%** | **3D render, no outlines** | cleaner panel seams; hexagon leak; arms ~30 deg |
| D | + grey mannequin proportion guide as image 4 | 45% | outlined drawing | arms unchanged |
| E | C + B + D combined | ~46% | mostly 3D, thin outlines back | back lost glow seams; worse than C |

Head share is measured on the front view's silhouette (top of head to neck, over total height).

## What measurably improved
1. **Reference image beats wording.** A 3D render as the finish/style ref is the first thing that removed the drawn-outline look. Earlier, "3D render, no outlines" in words did nothing (`orb2.r2.findings`). It also gave the biggest head gain (+5 points) and simpler seams, which suit Meshy better.
2. **Labelled blocks** gave a small gain (+4 points head). They're worth keeping for readability, but they're not a quality jump.
3. **Fewer refs.** Adding the mannequin and drawn refs to the render ref (E) brought outlines back. Each extra ref dilutes the strongest one.

## What did not work
- 4K is a resolution change only. Keep 2K for sheets, because views are re-made at 1536 in the split step.
- Arm angle: 45 degrees in words, and a mannequin showing 45 degrees, both gave ~30 degrees. Accept it, or fix it in the split step with an edit.
- Leak lists don't stop a strong ref feature. Alto's chest hexagon came through even when named in the list and when the prompt asked for "a small round dot". To avoid a leak, use a ref that doesn't show the feature.

## Recipe change
- Image 1 = a clean ortho render of an existing Meshy model in the target finish. Make it with `tools_render_ortho.py`. Pick a model with no features you don't want copied.
- Pass a `media_storage` upload by its `mediaURL`, not its UUID. Twice, the UUID gave "could not be found in storage" as a reference.
- Keep at most 3 refs. Drop the proportion guide.

## Confirmed through Meshy (runs `nb3ab.C_split_*`, `nb3ab.C_*_blank`, `nb3ab.C_meshy`, $1.50)
C's views were split at 1536, the eyes removed on the front and left, then run through Meshy 7.5 N1 (pose none, imageEnhancement off). Compared with shipped Orb2, using the ortho front renders:
- head share 47.5% vs 42.7%: the bigger head carries into 3D;
- the glow is continuous crisp seam lines instead of dotted constellation nodes (glow is 6.0% vs 4.1% of the figure);
- the visor is clean, and the finish quality is the same;
- the arms are still at about 30°.
The design differs from shipped Orb2: no rockets, and the hexagon chest node. Image: `research/nb3_render_ref_meshy_compare.jpg`.
