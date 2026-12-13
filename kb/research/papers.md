---
name: Research papers
description: Papers behind NB3 layers and perception, and multi-view-to-3D character methods
---
# Papers that bear on the pipeline

## NB3's own abilities
- **Image Generators are Generalist Vision Learners ("Vision Banana")**, Gabeur et al., Google, 2026. arXiv 2604.20329. Nano Banana Pro instruction-tuned on a little vision data does segmentation, metric depth and surface normals as RGB images, matching or beating specialists (depth δ1 0.929 vs Depth Anything 3's 0.918; Cityscapes 69.9 mIoU vs SAM 3's 65.2) while keeping generation quality. Depth is encoded by a power warp then a path along the RGB cube's edges (invertible); normals are camera-space, +x right, +y up, +z out. [V paper]
  - For us: NB3 can produce aligned depth/normal/segmentation maps of a concept view. Use them for QA and for labelling parts, not as final textures. Our prompt-only normal map test: `nb3/other-features.md`.
- **Qwen-Image-Layered: Towards Inherent Editability via Layer Decomposition**, CVPR 2026, arXiv 2512.15603. Open model that decomposes an image into RGBA layers. The same idea as NB3's layers, published and open. [V listing; abstract only skimmed]
  - For us: a fallback if NB3's split is not consistent across views; also explains why splits hallucinate occluded content (generative fill by design). [I]
- **FastLayered** (arXiv 2611.39707): training-free speed-up of image-to-layer generation. Background only. [C listing, not read]

## From views to 3D characters
- **StdGEN: Semantic-Decomposed 3D Character Generation from Single Images**, Tencent AI Lab and Tsinghua (CVPR 2025), arXiv 2411.05738. Makes separate meshes for body, clothes and hair: the input is first converted to an A-pose, then six orthographic RGB and normal views are generated, and a semantic reconstruction model extracts each part as its own surface. [V paper]
  - For us: the same plan works with our tools at a coarser level: NB3 A-pose views, NB3 layer split into body / outfit / hair per view, Meshy per part. Separated parts are what sellable avatars need (outfit toggles). [I]
- **Rotate Your Character (RCM): Revisiting Video Diffusion Models for High-Quality 3D Character Generation**, arXiv 2601.05722. Wan 2.2-based orbit video; first normalises any pose to a canonical A/T pose, then rotates; up to 4 reference images refine geometry. [V paper]
  - For us: confirms that **canonicalising the pose before views** is a core step, which supports fixing the A-pose at the concept stage (NB3 keeps the input pose: model card). [I]
- Also relevant, not read in full: NOVA-3D (non-overlapped views for anime character reconstruction, arXiv 2405.12505), Pippo (multi-view humans from one image, arXiv 2502.07785). [C listings]

## Gaps worth a search later
- Papers testing one-prompt multi-view sheets from general image models (none found; community guides only).
- Proportion drift in image-to-3D for stylised characters (our Shard problem).
