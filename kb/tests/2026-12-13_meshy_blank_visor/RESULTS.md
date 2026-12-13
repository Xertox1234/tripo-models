# Test: blank-visor inputs into Meshy 7.5 (2026-12-13)

Question: if Joe's views have an empty visor (no eyes painted on), does Meshy 7.5 N1 give a clean visor texture, so the FaceScreen eyes can be drawn by the app without painting the baked eyes out?

Source views: Joe's approved front, left, back views (Runware images). Spend: about $2.90 (inputs $0.42, two Meshy runs $2.40).

## Inputs (NB3)
| Run | What | Result |
|---|---|---|
| E_left_split | layers split of the left view: body vs eye+rim | Clean, but the split also took the glowing ear insides off the body layer. |
| F_back_transparent | back view copied with background transparent | Faithful, clean alpha, $0.04. |
| G_front_edit_blank | edit: "remove the eyes, leave the visor plate empty" | Clean plate, ear glow kept. Picked. |
| H / I left_edit_blank | same edit on the left view | Both fine (I re-ran after misreading the ear glow as an eye). |

## Meshy runs (meshy:meshy@7.5, 3 views, meshy-n1, polyCount 25000, a-pose)
| Run | Inputs | Result |
|---|---|---|
| M1 | transparent layer splits (E body + F) | Clean dark visor. Lost the ear glow. A little bulkier and rounder than Joe. |
| M2 | opaque edits (G + I) + original back | Clean visor with a crisp plate edge, ear glow kept, crisp seams, closest to Joe. **Best.** |

Both: 25,000 tris, wide A-pose, open hands, 5.1 MB raw. Renders: `meshy_blank_visor_compare.png` (M1, M2, Joe), `meshy_heads.png`, `inputs_contact.png`. Rendered headless in the container with `kb/tools_render_ortho.py` (bpy, Cycles CPU).

## Lessons
- [T] Blank-visor inputs give a clean visor texture. Use them for every FaceScreen character.
- [T] For Meshy input, prefer NB3 edits ("change one thing", opaque) over layer splits: splits remove more than asked (all glow near the face).
- [T] Meshy accepts transparent PNGs made on Runware; they work but gave a bulkier body here.
- [T] Look at close-ups before re-running: a glowing ear read as a leftover eye at thumbnail size.
