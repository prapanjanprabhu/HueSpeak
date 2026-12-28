"""Combine what the pixels measure with what the recogniser thinks.

A white shirt in a dim room measures as grey, and no amount of colour maths can
tell the two apart. The recogniser has seen many white shirts in dim rooms, so it
decides the colour family. It is vague beyond that, so the pixels decide the
shade ("navy", not just "blue"), the other colours and how much of each there is.
On photos taken by blind people this beat either source used alone or a fusion
led by the pixels; the figures are in the project documentation.
"""

import math
from dataclasses import replace

import numpy as np

from .colour.naming import NamedColour, nearest_in_family

_OPINION_WEIGHT = 2.0
_SHARE_FLOOR = 0.15  # how freely a family can win without being measured
_MAX_SHADE_SHIFT = 0.25  # OKLab distance beyond which a correction is absurd
_PRESENT = 0.05  # a measured colour this common is used as it is
_CLOSE_CALL = 0.9  # score gap under which we admit to a second possibility


def fuse(palette, opinion):
    """Return the palette with its leading colour settled."""
    measured = {}
    for swatch in palette:
        measured[swatch.colour.family] = measured.get(swatch.colour.family, 0) + swatch.share
    scores = {
        family: math.log(measured.get(family, 0) + _SHARE_FLOOR) + _OPINION_WEIGHT * math.log(p + 0.01)
        for family, p in opinion.items()
    }
    top = palette[0]
    for family in sorted(scores, key=scores.get, reverse=True):
        index = next((i for i, s in enumerate(palette) if s.colour.family == family and s.share >= _PRESENT), None)
        if index is not None:
            leader = palette[index]
            rest = palette[:index] + palette[index + 1 :]
            break
        word, distance = nearest_in_family(top.lab, family)
        if distance < _MAX_SHADE_SHIFT:
            leader = replace(top, colour=NamedColour(word, family))
            rest = [s for s in palette[1:] if s.colour.family != family]
            break

    best = scores[leader.colour.family]
    rivals = [f for f in scores if f != leader.colour.family and best - scores[f] < _CLOSE_CALL]
    doubt = None
    if rivals:
        rival = max(rivals, key=scores.get)
        doubt, distance = nearest_in_family(leader.lab, rival)
        if distance >= _MAX_SHADE_SHIFT:
            doubt = None
    leader = replace(leader, colour=replace(leader.colour, alternative=doubt))
    return [leader] + rest


def needs_opinion(palette):
    """Vivid colours survive bad light; pale, dark and dull ones do not."""
    lab = palette[0].lab
    return float(np.hypot(lab[1], lab[2])) < 0.10
