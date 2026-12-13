#!/bin/zsh
# Optimise a character GLB for the web and validate it.
# Usage: scripts/optimize.sh [--plain] in.glb [out.glb] [texture-size]
# Defaults: out = <in>_web.glb, textures capped at 1024 px, WebP textures, meshopt geometry.
# --plain: no geometry compression (no EXT_meshopt_compression), for a loader with no
#   MeshoptDecoder (Learning Studio's, as of Dec 2026: its CSP blocks WebAssembly). Instead the
#   vertex data is quantized (KHR_mesh_quantization: 16/8-bit integers, read natively by three.js,
#   no decoder), which roughly halves a skinned body. Everything else is the same.
# Note: this does not cut triangles much on its own. Reduce heavy parts in Blender first.
# QUANTIZE_NORMAL=8 (with --plain): store normals in 8 bits instead of the default 10 (i16), which
#   saves about 4 bytes a vertex; used for Joe, whose faceted body splits into many vertices.
set -e
COMPRESS=meshopt
[ "$1" = --plain ] && { COMPRESS=false; shift; }
IN="$1"
[ -z "$IN" ] && { echo "Usage: scripts/optimize.sh [--plain] in.glb [out.glb] [texture-size]"; exit 1; }
OUT="${2:-${IN%.glb}_web.glb}"
TEX="${3:-1024}"
gt() { npx --yes @gltf-transform/cli@4 "$@"; }

gt optimize "$IN" "$OUT" \
  --compress "$COMPRESS" \
  --texture-compress webp \
  --texture-size "$TEX" --join false --prune-attributes false
# --join false keeps every part as its own named node; join merged OrbEye.R into OrbEye.L and the
# torso into the neck, which breaks code that finds parts by name. A few extra draw calls are fine.
# --prune-attributes false keeps UVs that no texture in the file uses. The FaceScreen's UVs are only
# used by the face texture the tutor adds at runtime, so pruning would strip them and break the face.
# Defaults kept on: weld, simplify (small error), resample animations, prune unused data.
if [ "$COMPRESS" = false ]; then
  QARGS=()
  [ -n "${QUANTIZE_NORMAL:-}" ] && QARGS=(--quantize-normal "$QUANTIZE_NORMAL")
  gt quantize "$OUT" "$OUT" "${QARGS[@]}"
fi

echo "\n== Size =="
ls -lh "$IN" "$OUT" | awk '{print $5, $9}'
echo "\n== Validation =="
gt validate "$OUT"
