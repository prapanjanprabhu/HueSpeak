"""Combine what the pixels measure with what the recogniser thinks.

Pixels are precise about hue but cannot know the light: a white shirt in a dim
room measures as grey. The recogniser has learned what white shirts look like in
dim rooms, but is vague. So pixels propose the colours, and the recogniser may
reorder them or cross only the borders where light really does fool a camera.
"""

import math
from dataclasses import replace

from .colour.naming import LEXICON, NamedColour

# How much the recogniser's opinion counts. Set on the development photos.
TRUST = 0.6

# measured family -> {believable true family: word to say}
BORDERS = {
    "grey": {"white": "white", "black": "black", "blue": "blue", "brown": "brown"},
    "white": {"grey": "light grey", "yellow": "light yellow", "pink": "light pink"},
    "black": {"grey": "dark grey", "blue": "navy blue", "brown": "dark brown"},
    "brown": {"white": "cream", "grey": "grey", "black": "black", "red": "maroon", "orange": "orange"},
    "blue": {"black": "black", "grey": "grey", "purple": "purple", "green": "teal", "white": "white"},
    "purple": {"blue": "blue", "pink": "pink", "grey": "grey", "red": "maroon"},
    "pink": {"purple": "purple", "red": "red", "white": "white"},
    "red": {"pink": "pink", "brown": "brown", "orange": "orange"},
    "orange": {"red": "red", "yellow": "yellow", "brown": "brown"},
    "yellow": {"orange": "orange", "white": "cream", "green": "green", "brown": "brown"},
    "green": {"blue": "blue", "grey": "grey", "yellow": "yellow", "white": "white", "black": "black"},
}
# Weight given to a border colour that was not measured directly.
_BORDER_SHARE = 0.12


def _crossing_allowed(swatch, family):
    """Lightness limits stop absurd corrections such as mid grey becoming black."""
    lightness = float(swatch.lab[0])
    if family == "white":
        return lightness > 0.55
    if family == "black":
        return lightness < 0.42
    return True


def fuse(palette, opinion):
    """Return the palette with its leading colour settled."""
    measured = {}
    for swatch in palette:
        measured[swatch.colour.family] = measured.get(swatch.colour.family, 0) + swatch.share
    top = palette[0]
    candidates = dict(measured)
    for family in BORDERS[top.colour.family]:
        if _crossing_allowed(top, family):
            candidates[family] = candidates.get(family, 0) + _BORDER_SHARE * top.share

    def score(family):
        return math.log(candidates[family] + 0.01) + TRUST * math.log(opinion.get(family, 0) + 0.01)

    winner = max(candidates, key=score)
    if winner == top.colour.family:
        return palette
    for i, swatch in enumerate(palette):
        # Really present, and not a mere trace: bring it to the front.
        if swatch.colour.family == winner and swatch.share >= 0.25:
            return [swatch] + palette[:i] + palette[i + 1 :]
    if winner not in BORDERS[top.colour.family] or not _crossing_allowed(top, winner):
        return palette
    word = BORDERS[top.colour.family][winner]
    corrected = replace(top, colour=NamedColour(word, LEXICON[word][0], top.colour.name))
    rest = [s for s in palette[1:] if s.colour.name != word]
    return [corrected] + rest
