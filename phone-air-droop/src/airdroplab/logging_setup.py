"""File-backed event logger for the lab."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from airdroplab.storage import ensure_dirs, log_dir


def build_logger(name: str = "airdroplab") -> logging.Logger:
    ensure_dirs()
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    path = log_dir() / "lab.log"
    handler = logging.FileHandler(str(path), encoding="utf-8")
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    )
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


def format_event(message: str, log_path: Optional[Path] = None) -> str:
    line = "[%s] %s" % (stamp(), message)
    if log_path:
        try:
            with log_path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
        except OSError:
            pass
    return line
