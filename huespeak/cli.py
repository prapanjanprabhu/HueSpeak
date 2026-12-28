"""Command line: a folder of photos in, a CSV of spoken responses out."""

import argparse
import csv
import sys
import time
from pathlib import Path

from .image_io import list_images, load_image

COLUMNS = ["image", "response", "time_taken_seconds"]
UNREADABLE = "I could not read that photo. Please try again."


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="huespeak", description="Describe the colours in a folder of photos, offline."
    )
    parser.add_argument("images", type=Path, help="folder of photos")
    parser.add_argument("output", type=Path, nargs="?", default=Path("results.csv"), help="CSV to write")
    return parser.parse_args(argv)


def respond(assistant, path):
    """One photo to one response. A bad file must never stop the batch."""
    try:
        image = load_image(path)
    except Exception as error:  # Pillow raises many types for damaged files
        print(f"  cannot read {path.name}: {error}", file=sys.stderr)
        return UNREADABLE
    return assistant.describe(image)


def main(argv=None):
    args = parse_args(argv)
    if not args.images.is_dir():
        print(f"Folder not found: {args.images}", file=sys.stderr)
        return 2
    photos = list_images(args.images)
    if not photos:
        print(f"No photos found in {args.images}", file=sys.stderr)
        return 2

    # Fail now, not after the photos are processed, if the CSV cannot be written.
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.open("a").close()
    except OSError as error:
        print(f"Cannot write {args.output}: {error.strerror}. Is it open in Excel?", file=sys.stderr)
        return 2

    from .pipeline import ColourAssistant

    started = time.perf_counter()
    assistant = ColourAssistant()
    assistant.warm_up()
    print(f"Models loaded in {time.perf_counter() - started:.1f} s (once, not counted per photo)")

    total = 0.0
    # utf-8-sig so that Excel shows any non-English file names correctly.
    with open(args.output, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for i, path in enumerate(photos, 1):
            started = time.perf_counter()
            response = respond(assistant, path)
            taken = time.perf_counter() - started
            total += taken
            name = path.relative_to(args.images).as_posix()
            writer.writerow([name, response, f"{taken:.3f}"])
            file.flush()
            print(f"[{i}/{len(photos)}] {name}: {response} ({taken:.2f} s)")
    print(f"\n{len(photos)} photos, {total / len(photos):.2f} s each on average. Saved to {args.output}")
    return 0
