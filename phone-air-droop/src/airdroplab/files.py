"""Local test-file helpers. Reads only paths the operator already has."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional

from airdroplab.constants import SAMPLES_DIR
from airdroplab.models import TestFile


def inspect_file(path: str) -> TestFile:
    expanded = os.path.expanduser(path)
    p = Path(expanded)
    if not p.exists() or not p.is_file():
        return TestFile(path=str(p), name=p.name or path, size_bytes=0, exists=False)
    try:
        size = p.stat().st_size
    except OSError:
        size = 0
    return TestFile(path=str(p.resolve()), name=p.name, size_bytes=size, exists=True)


def list_sample_files() -> List[TestFile]:
    files: List[TestFile] = []
    if not SAMPLES_DIR.is_dir():
        return files
    for item in sorted(SAMPLES_DIR.iterdir()):
        if item.is_file() and not item.name.startswith("."):
            files.append(inspect_file(str(item)))
    return files


def pick_default_file() -> Optional[TestFile]:
    samples = list_sample_files()
    for item in samples:
        if item.exists:
            return item
    return None
