import numpy as np
import pytest

from huespeak.colour.naming import name_colour
from huespeak.colour.palette import extract_palette
from huespeak.colour.space import srgb_to_oklab


def lab(r, g, b):
    return srgb_to_oklab(np.array([r, g, b], np.uint8))


@pytest.mark.parametrize(
    "rgb, expected",
    [  # Published OKLab values for the sRGB primaries.
        ((255, 255, 255), (1.0, 0.0, 0.0)),
        ((255, 0, 0), (0.6280, 0.2249, 0.1258)),
        ((0, 255, 0), (0.8664, -0.2339, 0.1795)),
        ((0, 0, 255), (0.4520, -0.0325, -0.3115)),
    ],
)
def test_oklab_matches_reference(rgb, expected):
    assert np.allclose(lab(*rgb), expected, atol=1e-3)


@pytest.mark.parametrize(
    "rgb, family",
    [
        ((200, 30, 30), "red"), ((250, 130, 20), "orange"), ((250, 220, 30), "yellow"),
        ((40, 140, 60), "green"), ((30, 90, 200), "blue"), ((110, 50, 160), "purple"),
        ((245, 130, 175), "pink"), ((110, 70, 40), "brown"), ((15, 15, 15), "black"),
        ((130, 130, 130), "grey"), ((245, 245, 245), "white"),
    ],
)
def test_basic_families(rgb, family):
    assert name_colour(lab(*rgb)).family == family


def noisy(rgb, n, spread=6):
    rng = np.random.default_rng(0)
    return np.clip(np.array(rgb) + rng.normal(0, spread, (n, 3)), 0, 255).astype(np.uint8)


def test_shadow_does_not_create_a_second_colour():
    """A red cloth, half in shadow, is still just red."""
    shades = np.linspace(0.55, 1.0, 4000)[:, None]
    pixels = (np.array([[205, 35, 35]]) * shades).astype(np.uint8)
    palette = extract_palette(srgb_to_oklab(pixels))
    assert palette[0].colour.family == "red"
    assert palette[0].share > 0.95


def test_two_colours_are_kept_apart_with_shares():
    pixels = np.vstack([noisy((20, 50, 150), 3000), noisy((240, 240, 240), 1000)])
    palette = extract_palette(srgb_to_oklab(pixels))
    assert [s.colour.family for s in palette[:2]] == ["blue", "white"]
    assert palette[0].share == pytest.approx(0.75, abs=0.05)


def test_palette_handles_a_single_pixel():
    assert extract_palette(srgb_to_oklab(np.array([[255, 0, 0]], np.uint8)))[0].colour.family == "red"
