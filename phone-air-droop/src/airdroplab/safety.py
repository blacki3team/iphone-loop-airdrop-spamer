"""Safety banners, authorization gate, and capability lock."""

from __future__ import annotations

from typing import Callable, Optional

from airdroplab.constants import APP_NAME, APP_TAGLINE, MODE_LABEL, TRANSPORT_LABEL

DISCLAIMER = """
This is a LOCAL SIMULATION. It does not use Apple AirDrop.
It does not discover nearby phones, bypass permissions,
auto-accept/reject on another device, or send unsolicited
files. Use only on devices you own or are authorized to test.
""".strip()

REQUIRED_ACK = "AUTHORIZED"


class SafetyError(Exception):
    """Raised when a run is not allowed to start."""


def banner_lines() -> list:
    return [
        APP_NAME,
        "-" * 20,
        APP_TAGLINE,
        MODE_LABEL,
        TRANSPORT_LABEL,
    ]


def assert_local_only(attempts: int, delay_sec: int, timeout_sec: int) -> None:
    """Refuse settings that look like a flood / abuse pattern."""
    if attempts < 1:
        raise SafetyError("Attempts must be at least 1.")
    if attempts > 50:
        raise SafetyError("Attempts capped at 50 (no flood mode).")
    if delay_sec < 1:
        raise SafetyError("Delay must be at least 1 second (serial, not spam).")
    if timeout_sec < 3:
        raise SafetyError("Timeout must be at least 3 seconds so a human can decide.")


def confirm_authorized(
    reader: Callable[[str], str],
    writer: Optional[Callable[[str], None]] = None,
) -> bool:
    """Require the operator to type AUTHORIZED before a test starts."""

    def out(msg: str) -> None:
        if writer:
            writer(msg)
        else:
            print(msg)

    out("")
    out("=== START CONFIRMATION ===")
    out(DISCLAIMER)
    out("")
    out("Type AUTHORIZED to start, or anything else to cancel.")
    try:
        answer = (reader("> ") or "").strip()
    except EOFError:
        return False
    return answer.upper() == REQUIRED_ACK
