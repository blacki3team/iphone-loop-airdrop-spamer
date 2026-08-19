#!/bin/sh
# Run unit tests (works on iSH after: apk add python3)
set -e
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")"/.. && pwd)
export PYTHONPATH="$ROOT/src"
python3 -m unittest discover -s "$ROOT/tests" -v
