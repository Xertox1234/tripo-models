"""Mirror a front view to exact left-right symmetry.

Run: Blender -b --factory-startup -P scripts/mirror_front.py -- <in.png> <out.png> [--keep left|right]
Finds the symmetry axis (the column where the image best matches its own mirror, searched around the
subject's centre), then copies one half over the other. --keep picks the half that is kept, as seen in
the image (default left). The output has the input's size, with the axis moved to the image centre.
"""
import sys

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]


def load(path: str) -> np.ndarray:
    img = bpy.data.images.load(path)
    w, h = img.size[0], img.size[1]
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def save(arr: np.ndarray, path: str) -> None:
    h, w = arr.shape[:2]
    out = bpy.data.images.new("out", w, h, alpha=True)
    out.pixels.foreach_set(np.ascontiguousarray(arr, dtype=np.float32).ravel())
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    src, dst = args[0], args[1]
    keep = args[args.index("--keep") + 1] if "--keep" in args else "left"
    img = load(src)
    h, w = img.shape[:2]
    bg = np.median(np.concatenate([img[:8].reshape(-1, 4), img[-8:].reshape(-1, 4)]), axis=0)
    mask = np.abs(img[..., :3] - bg[:3]).sum(axis=2) > 0.08
    cols = np.where(mask.any(axis=0))[0]
    centre = int(round((cols[0] + cols[-1]) / 2))
    gray = img[..., :3].mean(axis=2)
    best, best_err = centre, float("inf")
    half = min(centre, w - centre) - 40
    for c in range(centre - 30, centre + 31):  # best mirror match near the bounding-box centre
        n = min(c, w - c, half)
        left = gray[:, c - n:c]
        right = gray[:, c:c + n][:, ::-1]
        err = float(np.mean((left - right) ** 2))
        if err < best_err:
            best, best_err = c, err
    out = np.tile(bg, (h, w, 1)).astype(np.float32)
    mid = w // 2
    n = min(best, w - best, mid)
    if keep == "left":
        part = img[:, best - n:best]
    else:
        part = img[:, best:best + n][:, ::-1]
    out[:, mid - n:mid] = part
    out[:, mid:mid + n] = part[:, ::-1]
    save(out, dst)
    print(f"[mirror] axis x={best} (bbox centre {centre}, err {best_err:.5f}), kept {keep} -> {dst}")


main()
