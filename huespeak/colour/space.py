"""Conversions between sRGB and OKLab.

OKLab is used because equal distances in it look roughly equally different to a
person, and because its lightness axis separates cleanly from hue. That lets us
discount shadows (lightness changes) without discounting real colour changes.
"""

import numpy as np

_RGB_TO_LMS = np.array(
    [
        [0.4122214708, 0.5363325363, 0.0514459929],
        [0.2119034982, 0.6806995451, 0.1073969566],
        [0.0883024619, 0.2817188376, 0.6299787005],
    ],
    dtype=np.float32,
)
_LMS_TO_LAB = np.array(
    [
        [0.2104542553, 0.7936177850, -0.0040720468],
        [1.9779984951, -2.4285922050, 0.4505937099],
        [0.0259040371, 0.7827717662, -0.8086757660],
    ],
    dtype=np.float32,
)

# Lookup table for 8-bit sRGB to linear light: much cheaper than a power per pixel.
_v = np.arange(256, dtype=np.float32) / 255.0
SRGB_TO_LINEAR = np.where(_v <= 0.04045, _v / 12.92, ((_v + 0.055) / 1.055) ** 2.4).astype(np.float32)


def linear_to_oklab(linear):
    lms = np.cbrt(np.maximum(linear @ _RGB_TO_LMS.T, 0))
    return lms @ _LMS_TO_LAB.T


def srgb_to_oklab(rgb):
    """Convert uint8 sRGB (..., 3) to float32 OKLab (..., 3)."""
    return linear_to_oklab(SRGB_TO_LINEAR[np.asarray(rgb, dtype=np.uint8)])


def chroma(lab):
    return np.hypot(lab[..., 1], lab[..., 2])


def hue_degrees(lab):
    return np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360


def hue_gap(a, b):
    """Smallest angle in degrees between two hues."""
    gap = abs(a - b) % 360
    return min(gap, 360 - gap)
