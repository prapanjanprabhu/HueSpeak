# HueSpeak

Say "Color", hear what matters. An offline colour assistant for a blind person's wearable camera.

HueSpeak takes a photo and returns one short sentence to be spoken aloud:

| Photo | Response |
|---|---|
| A checked shirt | Checked shirt, mostly black. |
| A person, dressed | Black top and black trousers. |
| Two colours that look alike | Grey paper, or possibly white. |
| Lights off | It is too dark to tell the colour. Please turn on a light and try again. |

These are real responses to photos taken by blind people (the VizWiz dataset).

## Run it

You need Python 3.10 or newer (tested on 3.12). The models are already in this folder.

**Windows**

```
run.bat "C:\path\to\photos" results.csv
```

**Linux or macOS**

```
./run.sh /path/to/photos results.csv
```

The first run installs four Python libraries, which needs the internet once. After that everything
is offline. On Ubuntu or Debian, first install the standard venv package:
`sudo apt install python3-venv`.

The second argument is optional and defaults to `results.csv` in the current folder. JPG, PNG, WebP,
BMP, TIFF and iPhone HEIC photos are read, including those in subfolders.

The CSV has three columns:

| Column | Meaning |
|---|---|
| `image` | File name |
| `response` | The sentence to speak |
| `time_taken_seconds` | From opening the photo to having the sentence. Loading the models happens once, before the first photo, and is not included |

A damaged photo gets a spoken apology in the CSV and does not stop the run.

## How it works

1. **Check the light.** Too dark or washed out: say so and stop.
2. **Find the subject** with U2-NetP, so the table under the mug is not the answer.
3. **Recognise it** with MobileCLIP-S0: what it is, its pattern, and its likely colour family.
4. **Separate garments** with SegFormer-B0, only when clothes or a person are seen. Skin and hair are dropped.
5. **Measure the colours** by clustering the subject's pixels in OKLab, a colour space that matches human vision.
6. **Combine.** The recogniser decides the family (white or grey?), the pixels decide the shade
   (navy or light blue?) and the other colours.
7. **Word it** in one sentence, admitting doubt when two families are close.

## Results

| Measure | Result |
|---|---|
| First colour spoken is right, 173 held-out photos taken by blind people | 130 (75%) |
| Time per photo, median | 1.15 s |
| Peak memory | 421 MB |
| Model files | 66 MB |

Speed and memory were measured on an Intel Core i3-1215U laptop in normal use, with two processor
threads. "Right" means at least 3 of 10 people named that colour family.

The full analysis, the approaches compared and the limitations are in
[docs/HueSpeak_Documentation.docx](docs/HueSpeak_Documentation.docx).

## Test it on your own photos

[test_photos/README.md](test_photos/README.md) has a list of 15 photos to take. Then:

```
.venv\Scripts\python scripts\evaluate.py        (Windows)
.venv/bin/python scripts/evaluate.py            (Linux or macOS)
```

## For developers

```
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python scripts\benchmark.py PHOTO_FOLDER
```

| Path | Purpose |
|---|---|
| `huespeak/pipeline.py` | The decisions, in order |
| `huespeak/respond.py` | Every sentence it can say |
| `huespeak/fusion.py` | Combining the recogniser with the pixels |
| `huespeak/colour/` | Colour space, names and palette |
| `huespeak/vision/` | The three models and the vocabulary |
| `scripts/build_text_bank.py` | Rebuilds the text bank after a vocabulary change |

`HUESPEAK_THREADS` sets the number of processor threads (default 2).

## Limits

- Do not rely on it for traffic lights, medicines or electrical wiring.
- White things in warm or dim light are the most common mistake: they can be called beige or grey.
- Model licences are listed in [THIRD_PARTY.md](THIRD_PARTY.md). Check them before any commercial use.
