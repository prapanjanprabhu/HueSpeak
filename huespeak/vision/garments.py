"""Split a dressed person into garments, so skin and hair never set the colour."""

from dataclasses import dataclass

import numpy as np
from PIL import Image

from .models import GarmentModel

ORDER = ["dress", "top", "skirt", "trousers", "scarf", "hat", "shoe", "bag"]
BODY = {"face", "hair", "arm", "leg"}
_MIN_SHARE = {"shoe": 0.004, "hat": 0.008, "bag": 0.01, "scarf": 0.015}


@dataclass
class Garment:
    name: str
    mask: np.ndarray
    share: float  # of the whole photo


class GarmentFinder:
    def __init__(self):
        self.model = GarmentModel()

    def find(self, image):
        """Return (garments, share of the photo that is skin or hair)."""
        labels = self.model.predict(image)
        names = np.array(self.model.LABELS)[labels]
        body = float(np.isin(names, list(BODY)).mean())
        garments = []
        for name in ORDER:
            mask = names == name
            share = float(mask.mean())
            if share < _MIN_SHARE.get(name, 0.03):
                continue
            full = Image.fromarray(mask).convert("L").resize(image.size, Image.Resampling.NEAREST)
            garments.append(Garment(name, np.asarray(full) > 0, share))
        return garments, body
