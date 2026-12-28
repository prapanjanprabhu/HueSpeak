"""Reduce a region of pixels to the few colours a person would list."""

from dataclasses import dataclass

import numpy as np

from .naming import NEUTRALS, NamedColour, name_colour
from .space import chroma, hue_degrees, hue_gap

_CLUSTERS = 7
_ITERATIONS = 8
_MAX_SAMPLES = 6000


@dataclass
class Swatch:
    lab: np.ndarray
    share: float
    colour: NamedColour


def _kmeans(points, k):
    """Small deterministic k-means with farthest-point seeding."""
    centres = [np.median(points, axis=0)]
    nearest = ((points - centres[0]) ** 2).sum(1)
    for _ in range(k - 1):
        # The 98th percentile, not the maximum: ignores lone noisy pixels.
        centres.append(points[np.argsort(nearest)[int(len(points) * 0.98)]])
        nearest = np.minimum(nearest, ((points - centres[-1]) ** 2).sum(1))
    centres = np.array(centres)
    for _ in range(_ITERATIONS):
        labels = ((points[:, None] - centres[None]) ** 2).sum(2).argmin(1)
        for i in range(k):
            member = points[labels == i]
            if len(member):
                centres[i] = member.mean(0)
    return labels


def _same_material(a, b):
    """True if two clusters look like one surface under different light."""
    if a.colour.family == b.colour.family and abs(a.lab[0] - b.lab[0]) < 0.30:
        return True
    dl = abs(a.lab[0] - b.lab[0])
    ca, cb = float(chroma(a.lab)), float(chroma(b.lab))
    if ca < 0.035 and cb < 0.035:
        # Greys: folds and shadows span some lightness, black against white does not.
        return dl < 0.17
    if min(ca, cb) > 0.035:
        return hue_gap(hue_degrees(a.lab), hue_degrees(b.lab)) < 16 and dl < 0.30
    return dl < 0.12 and np.hypot(*(a.lab[1:] - b.lab[1:])) < 0.03


def extract_palette(pixels_lab):
    """Return swatches for an (N, 3) OKLab array, most common colour first."""
    if len(pixels_lab) > _MAX_SAMPLES:
        pixels_lab = pixels_lab[:: len(pixels_lab) // _MAX_SAMPLES + 1]
    weighted = pixels_lab * np.array([0.7, 1.6, 1.6], np.float32)
    labels = _kmeans(weighted, min(_CLUSTERS, len(pixels_lab)))
    swatches = []
    for i in range(labels.max() + 1):
        member = pixels_lab[labels == i]
        if len(member):
            lab = np.median(member, axis=0)
            swatches.append(Swatch(lab, len(member) / len(pixels_lab), name_colour(lab)))

    swatches.sort(key=lambda s: -s.share)
    merged = []
    for swatch in swatches:
        home = next((m for m in merged if _same_material(m, swatch)), None)
        if home is None:
            merged.append(swatch)
            continue
        total = home.share + swatch.share
        # The bigger cluster sets the colour; smaller ones only nudge it.
        w = (home.share / total) ** 0.5
        home.lab = home.lab * w + swatch.lab * (1 - w)
        home.share = total
        home.colour = name_colour(home.lab)

    # Merging can make two entries speak the same word: join them.
    by_name = {}
    for swatch in sorted(merged, key=lambda s: -s.share):
        if swatch.colour.name in by_name:
            by_name[swatch.colour.name].share += swatch.share
        else:
            by_name[swatch.colour.name] = swatch
    return sorted(by_name.values(), key=lambda s: -s.share)


def is_neutral(swatch):
    return swatch.colour.family in NEUTRALS
