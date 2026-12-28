"""Spot photos that cannot give a trustworthy answer, and say how to fix them."""

from dataclasses import dataclass

import numpy as np

from .colour.space import srgb_to_oklab

TOO_DARK = "too_dark"
DIM = "dim"
TOO_BRIGHT = "too_bright"
GOOD = "good"


@dataclass(frozen=True)
class Quality:
    verdict: str
    typical_light: float
    brightest: float


def assess(image):
    """Judge exposure. A black shirt in good light must not count as a dark photo,
    so the test is on the brightest parts of the frame, not the average."""
    lightness = srgb_to_oklab(np.asarray(image)[::4, ::4])[..., 0]
    typical = float(np.median(lightness))
    brightest = float(np.percentile(lightness, 98))
    if brightest < 0.24:
        verdict = TOO_DARK
    elif brightest < 0.42:
        verdict = DIM
    elif float((lightness > 0.985).mean()) > 0.85:
        verdict = TOO_BRIGHT
    else:
        verdict = GOOD
    return Quality(verdict, typical, brightest)
