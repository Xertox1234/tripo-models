#!/bin/zsh
# Optimise a character GLB for the web and validate it.
# Usage: scripts/optimize.sh in.glb [out.glb] [texture-size]
# Defaults: out = <in>_web.glb, textures capped at 1024 px, WebP textures, meshopt geometry.
# Note: this does not cut triangles much on its own. Reduce heavy parts in Blender first.
set -e
IN="$1"
OUT="${2:-${IN%.glb}_web.glb}"
TEX="${3:-1024}"
gt() { npx --yes @gltf-transform/cli@4 "$@"; }

gt optimize "$IN" "$OUT" \
  --compress meshopt \
  --texture-compress webp \
  --texture-size "$TEX" --join false --prune-attributes false
# --join false keeps every part as its own named node; join merged OrbEye.R into OrbEye.L and the
# torso into the neck, which breaks code that finds parts by name. A few extra draw calls are fine.
# --prune-attributes false keeps UVs that no texture in the file uses. The FaceScreen's UVs are only
# used by the face texture the tutor adds at runtime, so pruning would strip them and break the face.
# Defaults kept on: weld, simplify (small error), resample animations, prune unused data.

echo "\n== Size =="
ls -lh "$IN" "$OUT" | awk '{print $5, $9}'
echo "\n== Validation =="
gt validate "$OUT"
