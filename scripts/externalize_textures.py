"""Move a GLB's embedded textures out into files beside it.

    python3 scripts/externalize_textures.py <in.glb> <out-dir> <name>

Writes <out-dir>/<name>.glb and one <name>-<role>.<ext> per image, where the
role is how a material uses it (basecolor, emissive, normal, orm).

Why: three's GLTFLoader reads an embedded image through fetch() on a blob:
URL. Learning Studio's production Content Security Policy has
connect-src 'self', which blocks that, so a model with embedded textures
loads there with no textures. An image the file names by uri is fetched from
the site itself, which the policy allows.

Plain Python, no Blender. The mesh data and everything else are unchanged.
"""

import json
import struct
import sys
from pathlib import Path

EXTENSIONS = {"image/webp": "webp", "image/png": "png", "image/jpeg": "jpg"}


def texture_source(texture: dict) -> int:
    webp = texture.get("extensions", {}).get("EXT_texture_webp")
    return webp["source"] if webp else texture["source"]


def image_roles(gltf: dict) -> dict[int, str]:
    """Image index to the role its first use gives it."""
    roles: dict[int, str] = {}
    for material in gltf.get("materials", []):
        pbr = material.get("pbrMetallicRoughness", {})
        slots = {
            "basecolor": pbr.get("baseColorTexture"),
            "orm": pbr.get("metallicRoughnessTexture") or material.get("occlusionTexture"),
            "normal": material.get("normalTexture"),
            "emissive": material.get("emissiveTexture"),
        }
        for role, slot in slots.items():
            if slot is not None:
                roles.setdefault(texture_source(gltf["textures"][slot["index"]]), role)
    return roles


def main() -> None:
    source, out_dir, name = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    data = source.read_bytes()
    magic, version, _length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        sys.exit(f"{source} is not a glTF 2 binary file")
    json_length = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_length])
    bin_start = 20 + json_length + 8
    binary = data[bin_start : bin_start + struct.unpack_from("<I", data, 20 + json_length)[0]]

    out_dir.mkdir(parents=True, exist_ok=True)
    roles = image_roles(gltf)
    taken: set[str] = set()
    moved: set[int] = set()
    for index, image in enumerate(gltf.get("images", [])):
        if "bufferView" not in image:
            continue
        view = gltf["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        role = roles.get(index, f"image{index}")
        if role in taken:
            role = f"{role}{index}"
        taken.add(role)
        file_name = f"{name}-{role}.{EXTENSIONS[image['mimeType']]}"
        (out_dir / file_name).write_bytes(binary[start : start + view["byteLength"]])
        moved.add(image.pop("bufferView"))
        image["uri"] = file_name
        print(f"  {file_name}  {view['byteLength'] / 1024:.1f} KB")

    # Rebuild the binary chunk from the views that are left, each on a 4-byte boundary.
    renumbered: dict[int, int] = {}
    kept_views = []
    packed = bytearray()
    for index, view in enumerate(gltf["bufferViews"]):
        if index in moved:
            continue
        start = view.get("byteOffset", 0)
        packed.extend(b"\0" * (-len(packed) % 4))
        view["byteOffset"] = len(packed)
        packed.extend(binary[start : start + view["byteLength"]])
        renumbered[index] = len(kept_views)
        kept_views.append(view)
    packed.extend(b"\0" * (-len(packed) % 4))
    gltf["bufferViews"] = kept_views
    gltf["buffers"][0]["byteLength"] = len(packed)
    for accessor in gltf.get("accessors", []):
        if "bufferView" in accessor:
            accessor["bufferView"] = renumbered[accessor["bufferView"]]
        for part in ("indices", "values"):
            sparse = accessor.get("sparse", {}).get(part)
            if sparse:
                sparse["bufferView"] = renumbered[sparse["bufferView"]]

    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    total = 12 + 8 + len(text) + 8 + len(packed)
    out = out_dir / f"{name}.glb"
    out.write_bytes(
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(text), b"JSON")
        + text
        + struct.pack("<I4s", len(packed), b"BIN\0")
        + bytes(packed)
    )
    print(f"  {out.name}  {total / 1024:.1f} KB")


if __name__ == "__main__":
    main()
