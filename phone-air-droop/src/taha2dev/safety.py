"""Safety banners and capability lock for WiFiLab."""

from __future__ import annotations

from typing import Callable, Optional

from taha2dev.constants import APP_NAME, APP_TAGLINE, BLOCKED_MODULES, MODE_LABEL, RADIO_LABEL

DISCLAIMER = """
This is a LOCAL WIFI TEST LAB. It does not use your radio to
scan neighbors, capture handshakes, crack passwords, send
deauth frames, or kick real users off a network.

"Show users" and "remove client" only change a fake lab table
on this device. Type AUTHORIZED to run a simulation.
""".strip()

REQUIRED_ACK = "AUTHORIZED"


class SafetyError(Exception):
    pass


def banner_lines() -> list:
    return [
        APP_NAME,
        "-" * 20,
        APP_TAGLINE,
        MODE_LABEL,
        RADIO_LABEL,
    ]


def blocked_list() -> str:
    return "\n".join("  BLOCKED  %s" % item for item in BLOCKED_MODULES)


def confirm_authorized(
    reader: Callable[[str], str],
    writer: Optional[Callable[[str], None]] = None,
) -> bool:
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
