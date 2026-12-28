"""Zero-shot recognition: compare an image vector with the stored text bank."""

from dataclasses import dataclass

import numpy as np

from .models import MODELS, ImageEncoder

_SCALE = 100.0  # CLIP's learned temperature


def _softmax(x):
    e = np.exp(x - x.max())
    return e / e.sum()


def _unit(x):
    return x / np.linalg.norm(x)


@dataclass(frozen=True)
class Recognition:
    noun: str
    kind: str
    noun_score: float
    kind_score: float  # total for the kind: "some garment" is easier than "a kurta"
    kinds: dict
    vector: np.ndarray
    colour_vector: np.ndarray  # leans on the whole photo, which judges light better


class Recogniser:
    def __init__(self):
        self.encoder = ImageEncoder()
        with np.load(MODELS / "text_bank.npz") as bank:
            self.bank = {k: bank[k] for k in bank.files}

    def recognise(self, whole, crop=None):
        """Blend the whole photo (context) with the subject crop (detail)."""
        photo = self.encoder.encode(whole)
        detail = photo if crop is None else self.encoder.encode(crop)
        vector = _unit(photo + 1.5 * detail)
        scores = _softmax(_SCALE * self.bank["object_vectors"] @ vector)
        kinds = {}
        for kind, score in zip(self.bank["object_kinds"], scores):
            kinds[str(kind)] = kinds.get(str(kind), 0.0) + float(score)
        kind = max(kinds, key=kinds.get)
        in_kind = np.where(self.bank["object_kinds"] == kind, scores, 0)
        best = int(in_kind.argmax())
        return Recognition(
            str(self.bank["object_nouns"][best]), kind, float(scores[best]), kinds[kind], kinds, vector,
            _unit(photo + 0.5 * detail),
        )

    def pattern(self, vector):
        scores = _softmax(_SCALE * self.bank["pattern_vectors"] @ vector)
        best = int(scores.argmax())
        return str(self.bank["pattern_names"][best]), float(scores[best])

    def colour_opinion(self, vector):
        """The model's own view of the colour, as {family: probability}."""
        scores = _softmax(_SCALE * self.bank["colour_vectors"] @ vector)
        return {str(n): float(s) for n, s in zip(self.bank["colour_names"], scores)}
