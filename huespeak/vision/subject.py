"""Decide which pixels are the thing the user is asking about."""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageFilter

from .models import SaliencyModel


@dataclass
class Subject:
    mask: np.ndarray  # bool, same size as the image
    box: tuple  # left, top, right, bottom
    coverage: float
    found: bool  # False when we fell back to the middle of the frame


def _centre_weight(h, w, sigma=0.45):
    y = np.linspace(-1, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    return np.exp(-(x**2 + y**2) / (2 * sigma**2 * 2))


class SubjectFinder:
    def __init__(self):
        self.model = SaliencyModel()

    def find(self, image):
        w, h = image.size
        saliency = self.model.predict(image)
        saliency = Image.fromarray((saliency * 255).clip(0, 255).astype(np.uint8)).resize((w, h))
        mask = np.asarray(saliency) > 128
        weight = _centre_weight(h, w)
        # Share of the frame, counting the middle more: people aim at what they mean.
        presence = float((mask * weight).sum() / weight.sum())
        if presence < 0.04:
            box = (int(w * 0.2), int(h * 0.2), int(w * 0.8), int(h * 0.8))
            mask = np.zeros((h, w), bool)
            mask[box[1] : box[3], box[0] : box[2]] = True
            return Subject(mask, box, float(mask.mean()), False)

        # Pull the edge in so background colour does not bleed into the subject.
        inner = Image.fromarray(mask).convert("L").filter(ImageFilter.MinFilter(7))
        inner = np.asarray(inner) > 0
        if inner.sum() > 0.5 * mask.sum():
            mask = inner
        ys, xs = np.nonzero(mask)
        l, r = np.percentile(xs, [1, 99])
        t, b = np.percentile(ys, [1, 99])
        px, py = 0.08 * (r - l) + 4, 0.08 * (b - t) + 4
        box = (max(0, int(l - px)), max(0, int(t - py)), min(w, int(r + px)), min(h, int(b + py)))
        return Subject(mask, box, float(mask.mean()), True)
