"""Incoming Transfer simulation screen (local prompt only)."""

from __future__ import annotations

import sys
import time
from typing import Callable, Optional

from airdroplab.constants import (
    RESULT_ACCEPTED,
    RESULT_FAILED,
    RESULT_REJECTED,
    RESULT_TIMEOUT,
)
from airdroplab.models import SessionState
from airdroplab.storage import write_control
from airdroplab.ui.ansi import box, clear_screen, cyan, gray, green, red, yellow
from airdroplab.ui.inputwait import interpret_decision, read_line_timeout


def render_incoming(state: SessionState, remaining: int) -> str:
    lines = [
        "SIMULATION — this device only",
        "",
        "File:   %s" % state.file_name,
        "Size:   %s" % state.file_size,
        "Sender: Taha2Dev Lab",
        "To:     %s" % state.device_name,
        "",
        "Attempt %d / %d" % (state.current, state.attempts),
        "Status: Waiting for user decision",
        "Time remaining: %ds" % remaining,
        "",
        "[A] ACCEPT     [R] REJECT",
        "[X] STOP       (or wait = TIMEOUT)",
    ]
    return "\n".join(
        [
            cyan("INCOMING TRANSFER"),
            box("Incoming Transfer (simulated)", lines),
            gray("Type A or R, then tap Enter."),
        ]
    )


def wait_for_user_decision(
    state: SessionState,
    timeout_sec: float,
    redraw: Optional[Callable[[str], None]] = None,
) -> str:
    last_shown = -1

    def tick(remaining: int) -> None:
        nonlocal last_shown
        if remaining == last_shown:
            return
        last_shown = remaining
        frame = render_incoming(state, remaining)
        if redraw:
            redraw(frame)
        else:
            clear_screen()
            sys.stdout.write(frame + "\n> ")
            sys.stdout.flush()

    deadline = time.time() + timeout_sec
    tick(int(timeout_sec))
    while True:
        remaining = deadline - time.time()
        if remaining <= 0:
            return RESULT_TIMEOUT
        raw = read_line_timeout(remaining, on_tick=tick)
        decision = interpret_decision(raw)
        if decision == "__STOP__":
            write_control("stop")
            return RESULT_FAILED
        if decision in (RESULT_ACCEPTED, RESULT_REJECTED):
            return decision
        if raw is None or decision == RESULT_TIMEOUT:
            return RESULT_TIMEOUT
        # Unknown or pause/resume keys: keep waiting until timeout.


def show_result_flash(result: str) -> None:
    if result == RESULT_ACCEPTED:
        print(green("ACCEPTED"))
    elif result == RESULT_REJECTED:
        print(red("REJECTED"))
    elif result == RESULT_TIMEOUT:
        print(yellow("TIMEOUT"))
    else:
        print(red(result))
    sys.stdout.flush()
