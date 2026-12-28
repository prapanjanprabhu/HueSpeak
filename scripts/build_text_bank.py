"""Developer tool: turn vocabulary.py into models/text_bank.npz.

Not needed to run HueSpeak: the text bank ships with the project.
Usage: python scripts/build_text_bank.py TEXT_MODEL.onnx TOKENIZER.json
(both from https://huggingface.co/Xenova/mobileclip_s0)
"""

import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from huespeak.vision import vocabulary as v  # noqa: E402


def main(model_path, tokenizer_path):
    session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(tokenizer_path).compile()

    def embed(texts):
        """Average the unit embeddings of several phrasings of one idea."""
        ids = np.zeros((len(texts), 77), np.int64)
        for row, text in zip(ids, texts):
            tokens = tokenizer.encode(text).ids
            row[: len(tokens)] = tokens
        out = session.run(None, {"input_ids": ids})[0]
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        mean = out.mean(0)
        return mean / np.linalg.norm(mean)

    objects = list(v.object_entries())
    np.savez_compressed(
        ROOT / "models" / "text_bank.npz",
        object_nouns=np.array([o[0] for o in objects]),
        object_kinds=np.array([o[1] for o in objects]),
        object_vectors=np.array([embed([t.format(o[2]) for t in v.OBJECT_TEMPLATES]) for o in objects], np.float32),
        pattern_names=np.array(list(v.PATTERNS)),
        pattern_vectors=np.array([embed(p) for p in v.PATTERNS.values()], np.float32),
        colour_names=np.array(v.COLOURS),
        colour_vectors=np.array(
            [embed([t.format(w) for w in v.COLOUR_WORDS.get(c, [c]) for t in v.COLOUR_TEMPLATES]) for c in v.COLOURS],
            np.float32,
        ),
    )
    print(f"{len(objects)} objects, {len(v.PATTERNS)} patterns, {len(v.COLOURS)} colours")


if __name__ == "__main__":
    main(*sys.argv[1:3])
