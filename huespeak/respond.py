"""Wording. Every sentence HueSpeak can say is built here.

Rules: the colour comes first, because that is what was asked. One short
sentence where possible. Never sound more certain than the measurement.
"""

from .vision.vocabulary import article

TOO_DARK = "It is too dark to tell the colour. Please turn on a light and try again."
TOO_BRIGHT = "The photo is washed out by bright light. Please turn away from the light and try again."
HAND = "I can mostly see a hand. Please point the camera at the item and try again."
NO_CLOTHES = "I can see a person, but not their clothes clearly. Please move the camera back and try again."
DIM_NOTE = " The light is low, so I may be wrong."

_PLURAL = {
    "trousers", "jeans", "shorts", "socks", "gloves", "shoes", "sandals", "slippers", "grapes", "strawberries",
    "leafy vegetables", "biscuits", "tablets", "keys", "pencils", "headphones", "glasses", "wires", "flowers",
    "tiles", "trees", "buildings", "clothes",
}
_UNCOUNTED = {
    "fabric", "bread", "meat", "rice", "coffee or tea", "paper", "soap", "nail polish", "lipstick", "yarn",
    "paint", "grass", "water", "sky", "hair", "underwear",
}


def join(words):
    words = list(words)
    if len(words) < 2:
        return "".join(words)
    return ", ".join(words[:-1]) + " and " + words[-1]


def capitalise(text):
    return text[0].upper() + text[1:]


def colours_phrase(palette):
    """'red', 'red and white', 'mostly red with some white', 'red, white and blue'."""
    main = palette[0]
    others = [s for s in palette[1:4] if s.share >= 0.10]
    if not others:
        return main.colour.name
    if main.share >= 0.62:
        return f"mostly {main.colour.name} with some {join(s.colour.name for s in others[:2])}"
    return join([main.colour.name] + [s.colour.name for s in others])


def short_colours(palette):
    """At most two colours, for lists where each item must stay brief."""
    return join(s.colour.name for s in palette[:2] if s is palette[0] or s.share >= 0.25)


def doubt_phrase(palette):
    """Mention a rival name only when the photo cannot separate the two."""
    rival = palette[0].colour.alternative
    if rival and rival not in {s.colour.name for s in palette}:
        return f", or possibly {rival}"
    return ""


def cloth(palette, noun, pattern):
    """A garment or fabric. The pattern matters for matching an outfit."""
    others = [s.colour.name for s in palette[1:3] if s.share >= 0.08]
    main = palette[0].colour.name
    if pattern == "plain" or not pattern:
        if not others or palette[0].share >= 0.80:
            return capitalise(f"{main} {noun}{doubt_phrase(palette)}.")
        return capitalise(f"{colours_phrase(palette)} {noun}.") if palette[0].share < 0.62 else capitalise(
            f"{main} {noun} with some {join(others)}."
        )
    if pattern == "printed":
        extra = f" in {join(others)}" if others else ""
        return capitalise(f"{main} {noun} with a print{extra}.")
    if not others:
        return capitalise(f"{pattern} {noun}, mostly {main}.")
    return capitalise(f"{pattern} {noun} in {join([main] + others)}.")


def item(palette, noun):
    """A recognised thing. With no noun, only the colour is claimed."""
    phrase = colours_phrase(palette)
    doubt = doubt_phrase(palette)
    if noun is None:
        if len(palette) == 1 or palette[1].share < 0.10:
            return capitalise(f"{palette[0].colour.name}{doubt}.")
        if doubt and " with some " in phrase:
            # The doubt is about the main colour, so it must be spoken next to it.
            return capitalise(phrase.replace(" with some ", f"{doubt}, with some ") + ".")
        return capitalise(f"{phrase}{'' if ' and ' in phrase else doubt}.")
    if " with some " in phrase:
        main, rest = phrase.removeprefix("mostly ").split(" with some ")
        return capitalise(f"{main} {noun} with some {rest}.")
    return capitalise(f"{phrase} {noun}{doubt if ' and ' not in phrase else ''}.")


def outfit(parts):
    """parts: [(garment name, colour phrase)] from head to toe."""
    phrases = [f"{colour} {name}" for name, colour in parts]
    if len(phrases) > 1 and any(" and " in colour for _, colour in parts):
        # Pause before the last garment, or its colours run into the one before.
        return capitalise(f"{', '.join(phrases[:-1])}, and {phrases[-1]}.")
    return capitalise(join(phrases) + ".")


def scene(regions, noun):
    """regions: [(place, colour name)], for wide views with no single subject."""
    place = "trees" if noun == "trees" else noun if noun in _UNCOUNTED | _PLURAL else article(noun)
    parts = [f"{colour} {where}".strip() for where, colour in regions]
    return capitalise(f"{join(parts)}. It looks like {place}.")


def pair(noun, left, right, same):
    if same:
        return capitalise(f"{left} {noun}. Both look the same colour.")
    return f"The {noun} look different: {left} on the left and {right} on the right."


def traffic_light(lamp):
    if lamp is None:
        return "I can see a traffic light, but not which colour is lit. Please do not rely on this to cross."
    return f"The traffic light looks {lamp}. Please check another way before you cross."
