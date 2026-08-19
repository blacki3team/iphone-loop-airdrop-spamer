"""Dashboard renderer for iPhone-width iSH terminals."""

from __future__ import annotations

from typing import List

from airdroplab.constants import APP_NAME, APP_TAGLINE, MODE_LABEL, TRANSPORT_LABEL, VERSION
from airdroplab.models import SessionState
from airdroplab.ui.ansi import (
    box,
    cyan,
    gray,
    green,
    hline,
    progress_bar,
    red,
    status_color,
    term_width,
    yellow,
)


def _avg_label(state: SessionState) -> str:
    avg = state.stats.average_response_ms
    if avg is None:
        return "—"
    seconds = avg / 1000.0
    return "%.1fs" % seconds


def render_header() -> str:
    width = term_width()
    return "\n".join(
        [
            cyan(APP_NAME),
            gray("-" * min(20, width)),
            yellow(APP_TAGLINE),
            gray(MODE_LABEL),
            gray(TRANSPORT_LABEL),
            gray("v%s" % VERSION),
        ]
    )


def render_dashboard(
    state: SessionState,
    extra_status: str = "",
    menu: bool = False,
) -> str:
    stats = state.stats
    chunks: List[str] = [render_header(), ""]

    chunks.append(
        box(
            "Test session",
            [
                "Device:  %s" % state.device_name,
                "File:    %s" % (state.file_name or "—"),
                "Size:    %s" % (state.file_size or "—"),
                "Attempts:%d   Delay:%ds" % (state.attempts, state.delay_sec),
                "Timeout: %ds" % state.timeout_sec,
            ],
        )
    )
    chunks.append("")

    current = state.current or 0
    attempt_line = "Attempt %d / %d" % (current, state.attempts)
    status_line = "Status: %s" % state.status
    if extra_status:
        status_line = extra_status

    chunks.append(box("Live progress", [attempt_line, status_line, progress_bar(stats.completion_pct)]))
    chunks.append("")

    chunks.append(
        box(
            "Statistics",
            [
                "Total:     %d" % stats.total,
                "Accepted:  %d" % stats.accepted,
                "Rejected:  %d" % stats.rejected,
                "Timeout:   %d" % stats.timeout,
                "Failed:    %d" % stats.failed,
                "Avg time:  %s" % _avg_label(state),
                "Complete:  %.1f%%" % stats.completion_pct,
            ],
        )
    )
    chunks.append("")

    history_lines = []
    for rec in state.history[-5:]:
        history_lines.append("#%d %s  %sms" % (rec.index, rec.result, rec.response_ms or "—"))
    if not history_lines:
        history_lines = ["(no transfers yet)"]
    chunks.append(box("Transfer history", history_lines))
    chunks.append("")

    event_lines = state.events[-6:] or ["(event log empty)"]
    chunks.append(box("Event log", event_lines))
    chunks.append("")

    if menu:
        chunks.append(hline())
        chunks.append(green("[S] START") + "  " + yellow("[P] PAUSE") + "  " + red("[X] STOP"))
        chunks.append(gray("[1] Device  [2] File  [3] Attempts"))
        chunks.append(gray("[4] Delay   [5] Timeout  [Q] Quit"))
        chunks.append(hline())

    last = state.last_result
    if last:
        chunks.append("Last result: %s" % status_color(last))

    return "\n".join(chunks)


def render_cli_status(state: SessionState) -> str:
    return "\n".join(
        [
            APP_NAME,
            "--------------------",
            "Test: AirDrop Simulation",
            "Attempts: %d" % state.attempts,
            "Current: %d/%d" % (state.current, state.attempts),
            "Accepted: %d" % state.stats.accepted,
            "Rejected: %d" % state.stats.rejected,
            "Timeout: %d" % state.stats.timeout,
            "Failed: %d" % state.stats.failed,
            "Status: %s" % state.status,
            "Mode: LOCAL SIMULATION ONLY",
        ]
    )


def render_idle_menu(device_name: str, file_name: str, attempts: int, delay: int, timeout: int) -> str:
    dummy = SessionState(
        session_id="idle",
        device_id="",
        device_name=device_name,
        file_path="",
        file_name=file_name,
        file_size="",
        attempts=attempts,
        delay_sec=delay,
        timeout_sec=timeout,
        current=0,
        status="IDLE",
        last_result="",
    )
    return render_dashboard(dummy, extra_status="Status: IDLE — configure then START", menu=True)
