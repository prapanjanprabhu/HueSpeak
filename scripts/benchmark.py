"""Measure time per photo and peak memory of the real command.

Usage: python scripts/benchmark.py PHOTO_FOLDER
Close other programs first: a busy computer gives slower figures.
"""

import csv
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]


def main(folder):
    with tempfile.TemporaryDirectory() as temp:
        output = Path(temp) / "results.csv"
        started = time.perf_counter()
        command = [sys.executable, "-m", "huespeak", str(Path(folder).resolve()), str(output)]
        process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.DEVNULL)
        watched, peak = psutil.Process(process.pid), 0
        while process.poll() is None:
            try:
                # A virtual environment on Windows starts Python as a child process.
                family = [watched, *watched.children(recursive=True)]
                peak = max(peak, sum(p.memory_info().rss for p in family))
            except psutil.NoSuchProcess:
                pass
            time.sleep(0.02)
        elapsed = time.perf_counter() - started
        if process.returncode:
            return process.returncode
        with open(output, encoding="utf-8-sig", newline="") as file:
            times = sorted(float(row["time_taken_seconds"]) for row in csv.DictReader(file))
    print(f"{len(times)} photos in {elapsed:.1f} s, including start-up")
    print(f"per photo: median {statistics.median(times):.2f} s, mean {statistics.mean(times):.2f} s, "
          f"slowest {times[-1]:.2f} s")
    print(f"peak memory: {peak / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
