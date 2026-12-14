"""Tint an emission map toward a target colour, keeping its brightness pattern (numpy only).

Meshy paints glow seams as pale, nearly white cores, and slim.py copies those pixels into the
emission map, so after the app's ACES tone mapping the glow reads cream, pale pink or grey-blue
instead of the brief's amber, crimson or cyan (measured on the review sheets, 2026-12-14).
`[slim.glow] tint = "#RRGGBB"` swaps the painted hue for the target while keeping how bright
each pixel is relative to the brightest seams; `tint_mix` (0 to 1, default 0.85) keeps a little of
the painted colour for a hot core. No `tint`: the map is left exactly as painted.
"""
from __future__ import annotations

import numpy as np  # pyright: ignore[reportMissingImports]


def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hex_to_srgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def tint(rgb_srgb: np.ndarray, target_hex: str, mix: float = 0.85, push: float = 1.0) -> np.ndarray:
    """rgb_srgb: (..., 3) sRGB-encoded emission colours in 0..1 (black where nothing glows).
    Returns sRGB-encoded colours of the target hue: brightness relative to the 95th percentile of
    the glowing pixels, full target colour at and above it, blended with the painted colour by mix.
    push > 1 raises the target's channels (brightest at 1) to that power: a more saturated colour
    than the brief, to make up for the app's tone mapping, which washes bright colours toward white."""
    lin = srgb_to_linear(rgb_srgb)
    lum = lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    on = lum > 1e-4
    if not on.any():
        return rgb_srgb
    ref = float(np.percentile(lum[on], 95))
    rel = np.clip(lum / max(ref, 1e-6), 0.0, 1.0)
    target = srgb_to_linear(hex_to_srgb(target_hex))
    target = target / max(float(target.max()), 1e-6)  # brightest channel at 1: the most light a texture holds
    target = target ** push
    out = (1.0 - mix) * lin + mix * target * rel[..., None]
    return linear_to_srgb(out)
