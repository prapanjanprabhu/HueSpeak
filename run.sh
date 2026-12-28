#!/usr/bin/env sh
# Usage: ./run.sh PHOTO_FOLDER [OUTPUT.csv]
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
if [ $# -lt 1 ]; then
  echo "Usage: ./run.sh PHOTO_FOLDER [OUTPUT.csv]"
  exit 2
fi
if [ ! -f "$ROOT/.venv/ready" ]; then
  echo "First run: installing libraries. This needs the internet once."
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/python" -m pip install --quiet --disable-pip-version-check -r "$ROOT/requirements.txt"
  echo ok > "$ROOT/.venv/ready"
fi
PYTHONPATH="$ROOT" exec "$ROOT/.venv/bin/python" -m huespeak "$@"
