"""Behaviour checks with drawn images, so no photos are needed to run them."""

import csv
import socket

import numpy as np
import pytest
from PIL import Image, ImageDraw

from huespeak import respond
from huespeak.cli import UNREADABLE, main
from huespeak.colour.naming import LEXICON, NamedColour
from huespeak.colour.palette import Swatch
from huespeak.image_io import load_image
from huespeak.pipeline import ColourAssistant, lit_lamp, split_pair


@pytest.fixture(scope="module")
def assistant():
    return ColourAssistant()


def test_dark_photo_asks_for_light(assistant):
    assert assistant.describe(Image.new("RGB", (320, 240), (4, 4, 5))) == respond.TOO_DARK


def test_white_out_asks_to_turn_away(assistant):
    assert assistant.describe(Image.new("RGB", (320, 240), (255, 255, 255))) == respond.TOO_BRIGHT


@pytest.mark.parametrize("rgb, word", [((190, 25, 30), "red"), ((25, 80, 190), "blue"), ((240, 210, 40), "yellow")])
def test_colour_filling_the_frame(assistant, rgb, word):
    assert word in assistant.describe(Image.new("RGB", (320, 240), rgb)).lower()


def test_description_is_repeatable(assistant):
    image = Image.new("RGB", (320, 240), (90, 160, 90))
    assert assistant.describe(image) == assistant.describe(image)


def traffic_light(lit):
    image = Image.new("RGB", (100, 240), (235, 180, 20))  # yellow casing
    draw = ImageDraw.Draw(image)
    lamps = {"red": (240, 40, 30), "yellow": (255, 220, 40), "green": (20, 230, 120)}
    for i, (name, rgb) in enumerate(lamps.items()):
        draw.ellipse((25, 15 + 75 * i, 75, 65 + 75 * i), fill=rgb if name == lit else (25, 25, 25))
    return np.asarray(image)


@pytest.mark.parametrize("lit", ["red", "green"])
def test_yellow_casing_is_not_a_yellow_light(lit):
    assert lit_lamp(traffic_light(lit)) == lit


def test_unlit_traffic_light_is_reported_as_unknown():
    assert lit_lamp(traffic_light(None)) is None


def test_traffic_answer_always_warns():
    for lamp in ("red", "yellow", "green"):
        assert "Please check another way" in respond.traffic_light(lamp)


def swatch(name, share, alternative=None):
    return Swatch(np.zeros(3), share, NamedColour(name, LEXICON[name][0], alternative))


def test_doubt_is_spoken_next_to_the_colour_it_is_about():
    palette = [swatch("black", 0.8, "teal"), swatch("dark blue", 0.2)]
    assert respond.item(palette, None) == "Mostly black, or possibly teal, with some dark blue."


def test_outfit_separates_garments_with_two_colours():
    assert respond.outfit([("top", "blue and white"), ("skirt", "red and black")]) == (
        "Blue and white top, and red and black skirt."
    )
    assert respond.outfit([("top", "black"), ("trousers", "blue")]) == "Black top and blue trousers."


def test_pair_is_split_at_the_gap():
    mask = np.zeros((50, 100), bool)
    mask[10:40, 5:40] = mask[10:40, 60:95] = True
    left, right = split_pair(mask)
    assert left[:, 50:].sum() == 0 and right[:, :50].sum() == 0
    assert split_pair(np.ones((50, 100), bool)) is None


def test_phone_rotation_is_applied(tmp_path):
    exif = Image.Exif()
    exif[0x0112] = 6  # stored sideways
    Image.new("RGB", (200, 100), "red").save(tmp_path / "a.jpg", exif=exif)
    assert load_image(tmp_path / "a.jpg").size == (100, 200)


def test_folder_to_csv_offline(tmp_path, monkeypatch):
    """The real command, with networking disabled and a damaged file included."""

    def no_network(*args, **kwargs):
        raise AssertionError("HueSpeak tried to use the network")

    monkeypatch.setattr(socket.socket, "connect", no_network)
    photos = tmp_path / "photos"
    photos.mkdir()
    Image.new("RGB", (300, 200), (200, 30, 30)).save(photos / "red.jpg")
    Image.new("RGBA", (300, 200), (30, 80, 200, 255)).save(photos / "blue.png")
    (photos / "broken.jpg").write_bytes(b"not a photo")
    (photos / "notes.txt").write_text("ignored")
    out = tmp_path / "out" / "results.csv"
    assert main([str(photos), str(out)]) == 0
    with open(out, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert list(rows[0]) == ["image", "response", "time_taken_seconds"]
    assert [r["image"] for r in rows] == ["blue.png", "broken.jpg", "red.jpg"]
    assert rows[1]["response"] == UNREADABLE
    assert all(float(r["time_taken_seconds"]) >= 0 for r in rows)


def test_unwritable_output_fails_clearly(tmp_path, capsys):
    Image.new("RGB", (30, 20)).save(tmp_path / "a.jpg")
    assert main([str(tmp_path), str(tmp_path)]) == 2  # the output is a folder
    assert "Cannot write" in capsys.readouterr().err


def test_missing_and_empty_folders_fail_clearly(tmp_path, capsys):
    assert main([str(tmp_path / "nope")]) == 2
    assert main([str(tmp_path)]) == 2
    assert "No photos found" in capsys.readouterr().err
