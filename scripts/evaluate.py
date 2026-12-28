"""Run HueSpeak on your own photos and compare with what you expected.

Usage: python scripts/evaluate.py [PHOTO_FOLDER]      (default: test_photos)

The folder needs an expected.csv with these columns:
  image      file name
  scenario   what the photo is testing
  expected   the response you would want to hear
  colours    colour words that must appear, separated by ";"
             write "navy blue|black" when either word is acceptable
Writes test_results.csv (open it in Excel and fill in "observations").
"""

import csv
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from huespeak.cli import respond  # noqa: E402
from huespeak.pipeline import ColourAssistant  # noqa: E402

FIELDS = ["image", "scenario", "expected", "actual", "colours_found", "time_taken_seconds", "observations"]


def colours_found(response, wanted):
    """'2 of 3': how many of the required colours were spoken."""
    groups = [g.split("|") for g in wanted.lower().split(";") if g.strip()]
    text = response.lower()
    hits = sum(any(re.search(rf"\b{re.escape(w.strip())}\b", text) for w in group) for group in groups)
    return hits, len(groups)


def previous_observations(path):
    """Keep notes typed into an earlier results file."""
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        return {row["image"]: row.get("observations", "") for row in csv.DictReader(file)}


def main(folder):
    sheet = folder / "expected.csv"
    with open(sheet, encoding="utf-8-sig", newline="") as file:
        cases = [row for row in csv.DictReader(file) if row["image"].strip()]
    missing = [c["image"] for c in cases if not (folder / c["image"]).exists()]
    for name in missing:
        print(f"Listed but not in the folder: {name}")
    cases = [c for c in cases if c["image"] not in missing]
    if not cases:
        print(f"No photos to test. Add photos to {folder} and list them in {sheet}.")
        return 1

    output = ROOT / "test_results.csv"
    notes = previous_observations(output)
    assistant = ColourAssistant()
    assistant.warm_up()
    full = 0
    with open(output, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        for case in cases:
            started = time.perf_counter()
            actual = respond(assistant, folder / case["image"])
            taken = time.perf_counter() - started
            hits, total = colours_found(actual, case["colours"])
            full += hits == total
            writer.writerow({
                "image": case["image"], "scenario": case["scenario"], "expected": case["expected"],
                "actual": actual, "colours_found": f"{hits} of {total}",
                "time_taken_seconds": f"{taken:.3f}", "observations": notes.get(case["image"], ""),
            })
            print(f"{'ok  ' if hits == total else 'MISS'} {case['image']}: {actual}")
    print(f"\nAll expected colours spoken in {full} of {len(cases)} photos. Saved to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "test_photos"))
