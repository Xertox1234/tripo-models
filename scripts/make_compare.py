"""Side-by-side comparison of concept options 1-4 with numbers under each.

Run: Blender -b --factory-startup -P make_compare.py -- <dir>
Writes <dir>/compare.png from <dir>/1.png .. 4.png (same height, light-grey background).
"""
import sys
from pathlib import Path

import bpy
import numpy as np  # pyright: ignore[reportMissingImports]

DIGITS = {  # 5x7 bitmaps
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
}


def load(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path))
    w, h = img.size[0], img.size[1]
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)  # bottom row first


def main() -> None:
    folder = Path(sys.argv[sys.argv.index("--") + 1])
    tiles = [load(folder / f"{i}.png") for i in range(1, 5)]
    size, pad, label_h, scale = 1024, 32, 160, 14
    bg = np.array([0.90, 0.905, 0.915, 1.0], dtype=np.float32)
    width = 4 * size + 5 * pad
    height = size + 2 * pad + label_h
    canvas = np.tile(bg, (height, width, 1))
    for i, tile in enumerate(tiles):
        x = pad + i * (size + pad)
        y = pad + label_h  # images above the labels (row 0 is the bottom)
        canvas[y:y + size, x:x + size] = tile[:size, :size]
        glyph = DIGITS[str(i + 1)]
        gx = x + size // 2 - (5 * scale) // 2
        gy = pad + (label_h - 7 * scale) // 2
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    yy = gy + (6 - r) * scale
                    xx = gx + c * scale
                    canvas[yy:yy + scale, xx:xx + scale] = (0.13, 0.13, 0.15, 1.0)
    out = bpy.data.images.new("compare", width, height, alpha=True)
    out.pixels.foreach_set(canvas.ravel())
    out.filepath_raw = str(folder / "compare.png")
    out.file_format = "PNG"
    out.save()
    print(f"[compare] {folder / 'compare.png'} {width}x{height}")


main()
