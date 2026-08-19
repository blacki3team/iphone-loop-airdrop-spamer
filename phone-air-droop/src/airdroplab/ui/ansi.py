"""ANSI helpers for a dark cybersecurity TUI on iPhone iSH."""

from __future__ import annotations

import os
import sys
from typing import Iterable, Optional

from airdroplab.constants import (
    BOLD,
    CLEAR,
    DIM,
    FG_CYAN,
    FG_GRAY,
    FG_GREEN,
    FG_MAGENTA,
    FG_RED,
    FG_WHITE,
    FG_YELLOW,
    HIDE_CURSOR,
    RESET,
    SHOW_CURSOR,
)


def color_enabled() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("AIRDROPLAB_COLOR", "").lower() in ("0", "false", "no"):
        return False
    return sys.stdout.isatty()


def wrap(text: str, code: str, enabled: Optional[bool] = None) -> str:
    if enabled is None:
        enabled = color_enabled()
    if not enabled:
        return text
    return "%s%s%s" % (code, text, RESET)


def cyan(text: str) -> str:
    return wrap(text, FG_CYAN + BOLD)


def green(text: str) -> str:
    return wrap(text, FG_GREEN + BOLD)


def red(text: str) -> str:
    return wrap(text, FG_RED + BOLD)


def yellow(text: str) -> str:
    return wrap(text, FG_YELLOW + BOLD)


def magenta(text: str) -> str:
    return wrap(text, FG_MAGENTA)


def gray(text: str) -> str:
    return wrap(text, DIM + FG_GRAY)


def white(text: str) -> str:
    return wrap(text, FG_WHITE)


def clear_screen() -> None:
    if color_enabled():
        sys.stdout.write(CLEAR)
    else:
        sys.stdout.write("\n" * 3)
    sys.stdout.flush()


def hide_cursor() -> None:
    if color_enabled():
        sys.stdout.write(HIDE_CURSOR)
        sys.stdout.flush()


def show_cursor() -> None:
    if color_enabled():
        sys.stdout.write(SHOW_CURSOR)
        sys.stdout.flush()


def term_width(default: int = 36) -> int:
    try:
        columns = int(os.environ.get("COLUMNS") or 0)
        if columns > 0:
            return max(32, min(columns, 72))
        size = os.get_terminal_size()
        return max(32, min(size.columns, 72))
    except (OSError, ValueError, AttributeError):
        return default


def hline(char: str = "─", width: Optional[int] = None) -> str:
    width = width or term_width()
    return char * width


def box(title: str, lines: Iterable[str], width: Optional[int] = None) -> str:
    width = width or term_width()
    inner = width - 2
    top = "┌" + "─" * inner + "┐"
    mid = "├" + "─" * inner + "┤"
    bot = "└" + "─" * inner + "┘"

    def row(text: str) -> str:
        clipped = text[:inner]
        return "│" + clipped.ljust(inner) + "│"

    out = [top, row(title), mid]
    for line in lines:
        out.append(row(line))
    out.append(bot)
    return "\n".join(out)


def progress_bar(pct: float, width: int = 22) -> str:
    pct = max(0.0, min(100.0, pct))
    filled = int(round((width * pct) / 100.0))
    filled = min(width, filled)
    bar = "█" * filled + "░" * (width - filled)
    return "[%s] %5.1f%%" % (bar, pct)


def status_color(status: str) -> str:
    mapping = {
        "ACCEPTED": green,
        "COMPLETE": green,
        "REJECTED": red,
        "FAILED": red,
        "STOPPED": red,
        "TIMEOUT": yellow,
        "WAITING": yellow,
        "SENDING": cyan,
        "DELAY": magenta,
        "PAUSED": magenta,
        "IDLE": gray,
    }
    fn = mapping.get(status, white)
    return fn(status)
