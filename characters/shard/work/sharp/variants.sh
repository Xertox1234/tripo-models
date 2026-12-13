#!/usr/bin/env bash
# Texture-quality variants of Shard's plain GLB, from sharp/base.glb (optimized, quantized, PNG/JPEG
# textures kept). One webp pass per slot (--slots takes one glob; braces do not work).
set -e
cd "$(dirname "$0")"
G() { npx --yes @gltf-transform/cli@4 "$@" >/dev/null 2>&1; }
# a: emissive lossless, the rest default WebP
G webp base.glb a.glb --slots emissiveTexture --lossless true
for s in normalTexture metallicRoughnessTexture baseColorTexture; do G webp a.glb a.glb --slots "$s"; done
# c: emissive lossless, colour quality 90, the rest default
G webp base.glb c.glb --slots emissiveTexture --lossless true
G webp c.glb c.glb --slots baseColorTexture --quality 90
for s in normalTexture metallicRoughnessTexture; do G webp c.glb c.glb --slots "$s"; done
ls -la ./*.glb ../../export/shard_web_plain.glb | awk '{print $5, $9}'
