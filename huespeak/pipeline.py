"""From a photo to one spoken sentence. This file holds the decisions only;
measuring, recognising and wording each live in their own module."""

import numpy as np
from PIL import Image

from . import respond
from .colour.palette import extract_palette
from .colour.space import chroma, hue_degrees, srgb_to_oklab
from .fusion import fuse, needs_opinion
from .quality import DIM, TOO_BRIGHT, TOO_DARK, assess
from .vision.garments import GarmentFinder
from .vision.recogniser import Recogniser
from .vision.subject import SubjectFinder

CLOTH = ("garment", "fabric")
NOUN_CONFIDENCE = 0.40  # below this we give the colour without naming the thing
CLOTH_CONFIDENCE = 0.45
PERSON_CONFIDENCE = 0.30
PATTERN_CONFIDENCE = 0.60
PAIRS = {"socks", "shoes", "gloves", "sandals", "slippers"}


class ColourAssistant:
    def __init__(self):
        self.subjects = SubjectFinder()
        self.recogniser = Recogniser()
        self.garments = GarmentFinder()

    def warm_up(self):
        """Load every model now, so the first user is not kept waiting."""
        for model in (self.subjects.model, self.recogniser.encoder, self.garments.model):
            model.session  # noqa: B018

    def describe(self, image):
        quality = assess(image)
        if quality.verdict == TOO_DARK:
            return respond.TOO_DARK
        if quality.verdict == TOO_BRIGHT:
            return respond.TOO_BRIGHT
        sentence = self._describe(image)
        return sentence + respond.DIM_NOTE if quality.verdict == DIM else sentence

    def _describe(self, image):
        pixels = np.asarray(image)
        subject = self.subjects.find(image)
        seen = self.recogniser.recognise(image, image.crop(subject.box))
        kinds = seen.kinds
        cloth = sum(kinds.get(k, 0) for k in CLOTH)
        person = kinds.get("person", 0)

        if seen.kind == "signal" and seen.kind_score > 0.6:
            return respond.traffic_light(lit_lamp(pixels[box_slice(subject.box)]))

        mask, worn = subject.mask, False
        if person > PERSON_CONFIDENCE or cloth > CLOTH_CONFIDENCE:
            garments, body = self.garments.find(image)
            worn = body > 0.03
            if worn and person > PERSON_CONFIDENCE and garments:
                return self._outfit(image, pixels, garments)
            if garments and worn:
                # Held up or half worn: keep the cloth, drop hands and arms.
                mask = max(garments, key=lambda g: (g.mask & subject.mask).sum()).mask
            if seen.kind == "person" and worn and not garments:
                return respond.NO_CLOTHES
        if seen.kind == "hand" and seen.kind_score > 0.6:
            return respond.HAND

        if mask.sum() < 200:
            mask = subject.mask
        opinion = self.recogniser.colour_opinion(seen.colour_vector)
        palette = fuse(extract_palette(srgb_to_oklab(pixels[mask])), opinion)

        if cloth > CLOTH_CONFIDENCE:
            return self._cloth(pixels, mask, palette, seen, worn)
        if seen.kind == "scene" and seen.kind_score > 0.6:
            return respond.scene(scene_regions(pixels), seen.noun)
        # A likely hand is not what was asked about: never announce "white hand".
        sure = seen.noun_score >= NOUN_CONFIDENCE and seen.kind not in ("person", "hand") and seen.noun != "surface"
        noun = seen.noun if sure else None
        return respond.item(palette, noun)

    def _outfit(self, image, pixels, garments):
        parts = []
        for garment in garments[:4]:
            palette = extract_palette(srgb_to_oklab(pixels[garment.mask]))
            if garment.share > 0.06 and needs_opinion(palette):
                close_up = self.recogniser.encoder.encode(image.crop(mask_box(garment.mask)))
                palette = fuse(palette, self.recogniser.colour_opinion(close_up))
            name = "shoes" if garment.name == "shoe" else garment.name
            parts.append((name, respond.short_colours(palette)))
        return respond.outfit(parts)

    def _cloth(self, pixels, mask, palette, seen, worn):
        noun = seen.noun if seen.noun_score >= NOUN_CONFIDENCE else "clothing" if seen.kind == "garment" else "fabric"
        if noun in PAIRS and not worn:
            halves = split_pair(mask)
            if halves:
                left, right = (extract_palette(srgb_to_oklab(pixels[h]))[0] for h in halves)
                same = left.colour.family == right.colour.family and np.linalg.norm(left.lab - right.lab) < 0.12
                return respond.pair(noun, left.colour.name, right.colour.name, same)
        pattern, score = self.recogniser.pattern(seen.vector)
        return respond.cloth(palette, noun, pattern if score >= PATTERN_CONFIDENCE else "plain")


def box_slice(box):
    left, top, right, bottom = box
    return slice(top, bottom), slice(left, right)


def mask_box(mask):
    ys, xs = np.nonzero(mask)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def split_pair(mask):
    """Two items side by side, separated by a clear gap: return both halves."""
    columns = mask.sum(0)
    filled = np.nonzero(columns)[0]
    if len(filled) < 20:
        return None
    left, right = filled[0], filled[-1]
    third = (right - left) // 3
    middle = columns[left + third : right - third]
    gap = left + third + int(middle.argmin())
    if middle.min() > 0.08 * columns.max():
        return None
    first, second = mask.copy(), mask.copy()
    first[:, gap:] = False
    second[:, :gap] = False
    small, large = sorted((first.sum(), second.sum()))
    return (first, second) if small > 0.35 * large else None


def lit_lamp(pixels):
    """Colour of the glowing lamp in a traffic light, or None if unclear."""
    small = Image.fromarray(pixels)
    small.thumbnail((240, 240))
    lab = srgb_to_oklab(np.asarray(small)).reshape(-1, 3)
    glowing = lab[(lab[:, 0] > 0.55) & (chroma(lab) > 0.13)]
    if len(glowing) < 12:
        return None
    hue = hue_degrees(glowing)
    votes = {
        "red": int(((hue < 45) | (hue > 345)).sum()),
        "yellow": int(((hue >= 60) & (hue < 112)).sum()),
        "green": int(((hue >= 135) & (hue < 200)).sum()),
    }
    # Many casings are painted yellow, so yellow only counts as a lamp when it is
    # small and nothing red or green is glowing. Red and green together: unclear.
    if votes["red"] >= 12 or votes["green"] >= 12:
        low, high = sorted((votes["red"], votes["green"]))
        if high < 3 * low:
            return None
        return "red" if votes["red"] == high else "green"
    if 12 <= votes["yellow"] < 0.08 * len(lab):
        return "yellow"
    return None


def scene_regions(pixels):
    """Main colour of the top, middle and bottom of a wide view."""
    bands = np.array_split(pixels, 3)
    names = [extract_palette(srgb_to_oklab(b[::2, ::2].reshape(-1, 3)))[0].colour.name for b in bands]
    if len(set(names)) == 1:
        return [("", "mostly " + names[0])]
    places = ["at the top", "in the middle", "at the bottom"]
    if names[0] == names[1]:
        return [(places[0], names[0]), (places[2], names[2])]
    if names[1] == names[2]:
        return [(places[0], names[0]), ("below", names[2])]
    return list(zip(places, names))
