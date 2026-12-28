# Third-party models

The model files in `models/` were not trained for this project.

| File | Model | Source | Licence |
|---|---|---|---|
| `u2netp.onnx` | U2-NetP (Qin et al., 2020) | github.com/danielgatis/rembg release v0.0.0 | Apache 2.0 |
| `mobileclip_s0_vision_int8.onnx` | MobileCLIP-S0 (Apple, 2024) | huggingface.co/Xenova/mobileclip_s0 | Apple licence, copy in `models/LICENSE-MobileCLIP`. Apple's own model pages list the weights as `apple-amlr`; check the terms before commercial use |
| `segformer_b0_clothes_int8.onnx` | SegFormer-B0 fine-tuned on ATR | huggingface.co/Xenova/segformer_b0_clothes (from mattmdjaga/segformer_b0_clothes) | Listed as MIT; the SegFormer base has its own NVIDIA licence. Check before commercial use |
| `text_bank.npz` | Built by `scripts/build_text_bank.py` | MobileCLIP-S0 text encoder | As MobileCLIP |
