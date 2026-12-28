"""Everything HueSpeak can recognise, grouped by how it should be described.

Edit this file, then run scripts/build_text_bank.py to refresh the text bank.
The text encoder is only needed for that step, never on the device.
"""

# kind -> {spoken noun: search phrase, or None to use the noun itself}
OBJECTS = {
    "garment": {
        "shirt": "a shirt", "t-shirt": "a t-shirt", "polo shirt": None, "sweater": None,
        "jacket": None, "coat": None, "hoodie": None, "dress": None, "skirt": None,
        "trousers": "a pair of trousers", "jeans": "a pair of blue denim jeans",
        "shorts": "a pair of shorts", "socks": "a pair of socks", "saree": "an Indian saree",
        "kurta": "an Indian kurta", "scarf": None, "tie": "a necktie", "cap": "a cap or hat",
        "gloves": "a pair of gloves", "underwear": None, "belt": "a leather belt",
        "shoes": "a pair of shoes", "sandals": "a pair of sandals", "slippers": None,
    },
    "fabric": {
        "fabric": "a close-up of fabric", "towel": None, "blanket": None, "bedsheet": "a bed sheet",
        "curtain": "window curtains", "carpet": "a carpet or rug", "pillow": "a pillow or cushion",
    },
    "food": {
        "apple": None, "banana": "a banana", "orange": "an orange fruit", "mango": "a mango fruit",
        "tomato": None, "lemon": "a lemon or lime", "grapes": None, "onion": None, "potato": None,
        "carrot": None, "bell pepper": None, "chilli": "a chilli pepper", "cucumber": None,
        "papaya": "a papaya fruit", "pomegranate": None, "guava": "a guava fruit",
        "watermelon": None, "strawberries": None, "leafy vegetables": None, "bread": None,
        "egg": None, "meat": "raw or cooked meat", "rice": "a plate of rice",
        "plate of food": "a plate of food", "cake": None, "biscuits": "biscuits or cookies",
        "drink": "a glass with a drink", "coffee or tea": "a cup of coffee or tea",
    },
    "object": {
        "bottle": None, "medicine bottle": None, "tablets": "medicine tablets or pills",
        "can": "a drink can or food can", "jar": None, "box": "a cardboard box", "packet": "a food packet",
        "mug": "a coffee mug", "cup": None, "glass": "a drinking glass", "bowl": None,
        "plate": "an empty plate", "spoon": "a spoon or fork", "knife": None, "pan": "a cooking pan or pot",
        "bucket": "a plastic bucket", "bag": "a handbag", "backpack": None, "suitcase": None,
        "wallet": None, "umbrella": None, "keys": "a set of keys", "pen": "a pen or pencil",
        "pencils": "a set of coloured pencils", "book": None, "notebook": None, "paper": "a sheet of paper",
        "card": "a plastic card", "banknote": "a banknote, paper money", "coin": None,
        "phone": "a mobile phone", "phone case": "a mobile phone case", "laptop": None,
        "keyboard": "a computer keyboard", "computer mouse": None, "headphones": None,
        "remote control": None, "watch": "a wristwatch", "glasses": "a pair of eyeglasses",
        "cable": "a cable", "wires": "electrical wires", "plug": "an electrical plug or socket",
        "switch": "a light switch", "toy": None, "teddy bear": None, "ball": None, "balloon": "balloons",
        "candle": None, "vase": None, "lamp": None, "clock": None, "toothbrush": None, "soap": "a bar of soap",
        "nail polish": "a bottle of nail polish", "lipstick": None, "comb": "a comb or hairbrush",
        "yarn": "a ball of yarn", "flowers": None, "flower": "a single flower", "plant": "a potted plant",
        "leaf": "a green leaf", "chair": None, "sofa": None, "table": None, "bed": None,
        "cupboard": "a cupboard or wardrobe", "fridge": "a refrigerator", "washing machine": None,
        "microwave": None, "door": None, "gate": "a metal gate", "sign": "a street sign or notice",
        "bin": "a dustbin", "paint": "a tin of paint",
    },
    "vehicle": {
        "car": None, "auto rickshaw": None, "bus": None, "truck": None, "motorbike": "a motorbike or scooter",
        "bicycle": None, "train": None,
    },
    "animal": {"dog": None, "cat": None, "bird": None, "cow": None, "fish": None, "horse": None},
    "person": {
        "person": "a person", "people": "a group of people", "face": "a close-up of a person's face",
        "outfit": "a person wearing an outfit, seen from head to toe",
        "clothes": "a person's chest, wearing a top",
    },
    "surface": {
        "wall": "a plain wall", "floor": "a floor", "wooden surface": "a wooden surface",
        "tiles": "tiles on a floor or wall", "surface": "a plain surface with nothing on it",
        "ceiling": None,
    },
    "scene": {
        "sky": "the sky", "grass": "a grass lawn", "trees": "trees outdoors", "water": "the sea or a lake",
        "street": "a street outdoors", "garden": None, "room": "the inside of a room",
        "kitchen": "the inside of a kitchen", "shop": "the inside of a shop",
        "sunset": None, "buildings": "buildings outdoors", "building": "a building",
    },
    "signal": {"traffic light": "a traffic light"},
    "indicator": {"indicator light": "a small glowing LED indicator light on a device"},
    "screen": {"screen": "a computer or television screen", "phone screen": "a phone screen showing an app"},
    "hair": {"hair": "a close-up of hair"},
    "hand": {"hand": "an empty human hand"},
}

OBJECT_TEMPLATES = ["a photo of {}.", "a blurry photo of {}.", "a close-up photo of {}.", "{}."]

# Checked only for cloth, where the pattern matters as much as the colour.
PATTERNS = {
    "plain": ["plain solid colour fabric", "plain clothing in one colour", "clothing with no pattern"],
    "striped": ["striped fabric", "clothing with stripes"],
    "checked": ["checked plaid fabric", "clothing with a plaid check pattern"],
    "floral": ["fabric with a floral pattern", "clothing with flowers printed on it"],
    "polka dot": ["polka dot fabric", "clothing with polka dots"],
    "patterned": ["fabric with a busy decorative pattern", "clothing with a colourful abstract print"],
    "printed": ["a t-shirt with a logo or picture on the front", "clothing with text printed on it"],
}

# Used only to settle near ties in the pixel measurement (navy against black, say).
COLOURS = ["black", "grey", "white", "brown", "red", "orange", "yellow", "green", "blue", "purple", "pink"]
COLOUR_WORDS = {"grey": ["grey", "gray"], "brown": ["brown", "beige"], "blue": ["blue", "navy blue"]}
COLOUR_TEMPLATES = ["a photo of a {} object.", "a {} thing.", "something {}.", "{} fabric.", "the color {}."]


def article(noun):
    return ("an " if noun[0] in "aeiou" else "a ") + noun


def object_entries():
    """Yield (noun, kind, phrase) in a stable order."""
    for kind, nouns in OBJECTS.items():
        for noun, phrase in nouns.items():
            plural = noun.endswith("s") and noun not in ("bus", "glass")
            yield noun, kind, phrase or (noun if plural else article(noun))
