"""Turn a measured colour into a word a person would actually say.

Each spoken name owns one or more reference colours. A measurement takes the
name of the nearest reference in OKLab. Names belong to a family (the eleven
basic colour terms), which is what we compare when deciding whether two colours
are "the same colour" to a listener.
"""

from dataclasses import dataclass

import numpy as np

from .space import srgb_to_oklab

# spoken name -> (family, reference sRGB values)
LEXICON = {
    "black": ("black", ["000000", "121212", "1e1e1e", "2a2a2a", "231f20", "1a1c22"]),
    "dark grey": ("grey", ["404040", "4d4d4d", "585858", "474a4f", "4e4a47"]),
    "grey": ("grey", ["6e6e6e", "808080", "929292", "7c8288", "88837d"]),
    "light grey": ("grey", ["a9a9a9", "b8b8b8", "c6c6c6", "b0b6bc", "bcb7b0"]),
    "white": ("white", ["d9d9d9", "e6e6e6", "f2f2f2", "ffffff", "e4e8ec", "efece6"]),
    "cream": ("white", ["f3e9cf", "f7f0d8", "e9dfc5", "fff4d6"]),
    "beige": ("brown", ["d9c7a5", "cdb894", "e0cdb0", "c9b79c", "d2bfa8"]),
    "tan": ("brown", ["c19a6b", "b8956a", "bd9b75"]),
    "brown": ("brown", ["7b4a24", "8b5a2b", "6b4423", "8a6242", "96683f", "775a45"]),
    "dark brown": ("brown", ["3b2414", "4a2c17", "41291a", "4a382c", "33241b"]),
    "red": ("red", ["d01c1f", "e6211e", "ff0000", "b81d1d", "d8322c", "c63a3a"]),
    "dark red": ("red", ["8b0f14", "9a1b1b", "7a1015", "8a2a2a"]),
    "maroon": ("red", ["5c0f1c", "6a1525", "4f1219", "722f3a", "5a2a30"]),
    "orange": ("orange", ["ff7f11", "f28c28", "e8681a", "ff9a33", "e07b30", "f26a1b"]),
    "dark orange": ("orange", ["c4570c", "b9531a", "c2632a"]),
    "peach": ("orange", ["ffcba4", "f8b88b", "f2c1a0"]),
    "yellow": ("yellow", ["d6cc1e", "c8bd20", "bfb51f", "ffe600", "f7d417", "ffee55", "e8cb2c", "fff27a", "f5c518"]),
    "mustard yellow": ("yellow", ["c99a1b", "b98b1a", "d1a53a"]),
    "light yellow": ("yellow", ["fff6a8", "f6eb9e"]),
    "olive green": ("green", ["6b6b23", "5a5c2a", "7a7a38", "4d5026"]),
    "green": ("green", ["2e8b3d", "1f9d3a", "3c9a4a", "4caf50", "4a8a52", "2f7d4f", "5a9a3a"]),
    "light green": ("green", ["90d58c", "a8dba0", "b5dfa9", "9ccc65", "a9c9a0"]),
    "dark green": ("green", ["3f6b2f", "3c5e2e", "44602f", "12401f", "1b4d2b", "0f3322", "2c4a33", "2a4420"]),
    "lime green": ("green", ["a4d422", "8ed119", "b8e03a", "78d63c"]),
    "teal": ("blue", ["0f7c7c", "1a8a8a", "0b6067", "2f7f80", "14535a"]),
    "turquoise": ("blue", ["30c9c0", "40d6cf", "5fcfc8", "2ab5b5"]),
    "light blue": ("blue", ["9cc9ea", "aed4ee", "8ebce0", "87ceeb", "b3cde0", "9db8d2"]),
    "blue": ("blue", ["1f5fc4", "2a6fdb", "0b4fd0", "3a78c2", "2f62a8", "1e90ff", "4a7fb5", "2b4fa0"]),
    "dark blue": ("blue", ["1c3f7a", "1a3470", "2a4a78", "30507a"]),
    "navy blue": ("blue", ["101d42", "17264d", "1b2a4a", "0d1633", "242f4b"]),
    "purple": ("purple", ["6b2fa0", "7d3cb5", "5a2a86", "8a4fb0", "74508f"]),
    "dark purple": ("purple", ["3a1a4f", "442058", "3d2747"]),
    "lavender": ("purple", ["c3b1e1", "b49fdc", "cdbfe6", "b3a0cc"]),
    "pink": ("pink", ["f48fb1", "ff80ab", "ee7fa6", "e98aa5", "f0a0b8", "d97f98"]),
    "light pink": ("pink", ["f9cfd9", "f6c1cf", "f2d0d5"]),
    "hot pink": ("pink", ["e6217f", "f0379a", "d81b72", "ff1493", "d6457f"]),
    "magenta": ("pink", ["b5177a", "c21e9a", "a51d6b"]),
}

NEUTRALS = {"black", "grey", "white"}

_names, _refs = [], []
for _name, (_family, _hexes) in LEXICON.items():
    for _h in _hexes:
        _names.append(_name)
        _refs.append([int(_h[i : i + 2], 16) for i in (0, 2, 4)])
_REFS = srgb_to_oklab(np.array(_refs, np.uint8))
_FAMILY = np.array([LEXICON[n][0] for n in _names])

# Lightness is discounted a little: it depends on exposure, hue does not.
_WEIGHTS = np.array([0.75, 1.6, 1.6], np.float32)

# If another family is nearly as close, the name is a coin toss and we say so.
_AMBIGUOUS_RATIO = 1.12


@dataclass(frozen=True)
class NamedColour:
    name: str
    family: str
    alternative: str | None = None  # a close rival from another family


def name_colour(lab):
    distance = np.linalg.norm((_REFS - np.asarray(lab, np.float32)) * _WEIGHTS, axis=1)
    best = int(distance.argmin())
    family = str(_FAMILY[best])
    rivals = np.where(_FAMILY == family, np.inf, distance)
    rival = int(rivals.argmin())
    close = rivals[rival] < distance[best] * _AMBIGUOUS_RATIO + 0.004
    return NamedColour(_names[best], family, _names[rival] if close else None)


def nearest_in_family(lab, family):
    """The word for this shade if we already know its family, and how far off it is."""
    distance = np.linalg.norm((_REFS - np.asarray(lab, np.float32)) * _WEIGHTS, axis=1)
    distance[_FAMILY != family] = np.inf
    best = int(distance.argmin())
    return _names[best], float(distance[best])
