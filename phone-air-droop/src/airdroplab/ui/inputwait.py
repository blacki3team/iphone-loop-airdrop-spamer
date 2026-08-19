"""Non-blocking-ish stdin wait with timeout (iSH line-buffered)."""

from __future__ import annotations

import select
import sys
import time
from typing import Callable, Optional

from airdroplab.constants import RESULT_ACCEPTED, RESULT_FAILED, RESULT_REJECTED, RESULT_TIMEOUT
from airdroplab.storage import read_control


def _stdin_ready(timeout: float) -> bool:
    try:
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        return bool(ready)
    except (OSError, ValueError):
        time.sleep(min(0.5, max(0.05, timeout)))
        return False


def drain_command() -> Optional[str]:
    """Non-blocking read of a control key (P/X/C) during delay screens."""
    if not sys.stdin.isatty():
        return None
    if not _stdin_ready(0):
        return None
    try:
        line = sys.stdin.readline()
    except EOFError:
        return None
    return interpret_decision((line or "").strip())


def read_line_timeout(timeout_sec: float, on_tick: Optional[Callable[[int], None]] = None) -> Optional[str]:
    """Wait up to timeout_sec for a full line. Returns None on timeout."""
    deadline = time.time() + timeout_sec
    while True:
        remaining = deadline - time.time()
        if remaining <= 0:
            return None
        if on_tick:
            on_tick(max(0, int(remaining)))
        action = read_control()
        if action == "stop":
            return "__STOP__"
        slice_t = 1.0 if remaining >= 1 else remaining
        if _stdin_ready(slice_t):
            try:
                line = sys.stdin.readline()
            except EOFError:
                return None
            if line == "":
                return None
            return line.strip()


def interpret_decision(raw: Optional[str]) -> Optional[str]:
    if raw is None:
        return RESULT_TIMEOUT
    token = raw.strip().lower()
    if token in ("__stop__",):
        return "__STOP__"
    if token in ("a", "accept", "y", "yes"):
        return RESULT_ACCEPTED
    if token in ("r", "reject", "n", "no"):
        return RESULT_REJECTED
    if token in ("x", "stop", "q"):
        return "__STOP__"
    if token in ("p", "pause"):
        return "__PAUSE__"
    if token in ("c", "continue", "resume"):
        return "__RESUME__"
    if token == "":
        return None
    return RESULT_FAILED if token == "fail" else None
