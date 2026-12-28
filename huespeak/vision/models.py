"""Thin wrappers around the three ONNX models.

Sessions are created on first use, so the garment model costs nothing until a
photo with clothes turns up.
"""

import os
from functools import cached_property
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

MODELS = Path(__file__).resolve().parents[2] / "models"
_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
_STD = np.array([0.229, 0.224, 0.225], np.float32)
# Two threads mimic a small device and stay polite on a shared one.
_THREADS = int(os.environ.get("HUESPEAK_THREADS", 2))


class OnnxModel:
    def __init__(self, filename):
        self.path = MODELS / filename

    @cached_property
    def session(self):
        if not self.path.exists():
            raise FileNotFoundError(f"Model file is missing: {self.path}")
        options = ort.SessionOptions()
        options.intra_op_num_threads = _THREADS
        options.inter_op_num_threads = 1
        options.enable_cpu_mem_arena = False  # lower resident memory for a small speed cost
        options.log_severity_level = 3
        return ort.InferenceSession(str(self.path), options, providers=["CPUExecutionProvider"])

    def run(self, tensor):
        name = self.session.get_inputs()[0].name
        return self.session.run(None, {name: tensor})[0]


def _to_tensor(image, size, normalise):
    x = np.asarray(image.resize((size, size), Image.Resampling.BILINEAR), np.float32) / 255.0
    if normalise:
        x = (x - _MEAN) / _STD
    return x.transpose(2, 0, 1)[None].astype(np.float32)


class SaliencyModel(OnnxModel):
    """U2-NetP: how strongly each pixel belongs to the thing being photographed."""

    def __init__(self):
        super().__init__("u2netp.onnx")

    def predict(self, image):
        return self.run(_to_tensor(image, 320, True))[0, 0]


class ImageEncoder(OnnxModel):
    """MobileCLIP-S0 image tower: a picture as one unit vector."""

    def __init__(self):
        super().__init__("mobileclip_s0_vision_int8.onnx")

    def encode(self, image):
        vector = self.run(_to_tensor(image, 256, False))[0]
        return vector / np.linalg.norm(vector)


class GarmentModel(OnnxModel):
    """SegFormer-B0: labels each pixel with a garment or body part."""

    LABELS = [
        "background", "hat", "hair", "sunglasses", "top", "skirt", "trousers", "dress", "belt",
        "shoe", "shoe", "face", "leg", "leg", "arm", "arm", "bag", "scarf",
    ]

    def __init__(self):
        super().__init__("segformer_b0_clothes_int8.onnx")

    def predict(self, image):
        """Return a small map of label indices (a quarter of the input size)."""
        return self.run(_to_tensor(image, 384, True))[0].argmax(0)
