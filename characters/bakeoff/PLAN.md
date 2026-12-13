# Bake-off plan (draft, waiting for the test character choice)

One axis changed at a time; seeds fixed; runs one at a time (16 GB Mac).

## Input axis (Tripo v3.1, same settings as the baseline)
- A baseline: existing generation (3 views, Tripo textures), free
- B one front image only
- C four views (front, left, back, approved right)
- D separate parts (generateParts, untextured)
- E clean flat materials re-done in Blender on the best mesh (no credits)

## Model shortlist (from the Runware models review, doc https://claude.ai/artifact/KD5sJE51iy1KarkfSekcd4)
3D, on one approved view set, fixed seeds. Check model_schema before each run.
- M-A Tripo v3.1 quad true, faceLimit 10000, FBX, detailed texture ($0.45, baseline)
- M-B Tripo v3.1 smartLowPoly true, faceLimit 15000, GLB (~$0.50, multiview untested)
- M-C Tripo H3.5 (tripo:v3.5@0) faceLimit 15000, forwardAxis -y, removeLighting true ($0.50, GLB tris only)
- M-D Meshy 7.5 topology quad, FBX, polyCount 15000, a-pose, meshy-n1 texture ($1.20)
- M-E Rodin Gen-2 meshMode Quad, quality low (~8k quads), taPose true ($0.40)
- M-F rigid robots only: Tripo H3.5 generateParts, untextured ($0.60)
Views (optional): Nano Banana 2.1 (baseline), Nano Banana 3 (google:gemini-nano-banana@3), Kling IMAGE 4.0 (klingai:kling-image@4.0, all 4 views in one call).
Skipped: Hy3D 3.1 Pro (needs 8 fixed angles, licence limits), TRELLIS.2 and SAM 3D (single image only).

## Scores per variant
geometry, cleanup effort (minutes and steps), texture look at app size, triangles, GLB size after optimize.
