"""Dashboard renderer."""

from __future__ import annotations

from typing import List

from taha2dev.constants import APP_NAME, APP_TAGLINE, MODE_LABEL, RADIO_LABEL, VERSION
from taha2dev.hardening import assess_ap
from taha2dev.models import LabAccessPoint, SessionState
from taha2dev.safety import blocked_list
from taha2dev.ui.ansi import box, cyan, gray, green, hline, progress_bar, red, yellow


def render_header() -> str:
    return "\n".join(
        [
            cyan(APP_NAME),
            gray("-" * 20),
            yellow(APP_TAGLINE),
            gray(MODE_LABEL),
            gray(RADIO_LABEL),
            gray("v%s" % VERSION),
        ]
    )


def render_ap_panel(ap: LabAccessPoint) -> str:
    associated = [c for c in ap.clients if c.associated]
    return box(
        "Lab access point (simulated)",
        [
            "SSID:    %s" % ap.ssid,
            "Sec:     %s" % ap.security,
            "WPS:     %s" % ("ON (lab flag)" if ap.wps_enabled else "off"),
            "Channel: %d  %s" % (ap.channel, ap.band),
            "RSSI:    %d dBm (sim)" % ap.rssi_dbm,
            "Clients: %d associated (sim)" % len(associated),
            ap.note[:34],
        ],
    )


def render_users(ap: LabAccessPoint) -> str:
    lines = []
    for client in ap.clients:
        flag = "UP" if client.associated else "OUT"
        lines.append("%s %s  %s" % (flag, client.name, client.ip_label))
        lines.append("   %s" % client.mac_label)
    if not lines:
        lines = ["(no lab clients)"]
    return box("Lab users (NOT a live STA list)", lines)


def render_findings(ap: LabAccessPoint) -> str:
    findings, score = assess_ap(ap)
    lines = ["Score: %d/100 (lab checklist)" % score]
    for item in findings:
        lines.append("%s  %s" % (item.severity, item.title))
    return box("Hardening assessment (sim)", lines) + "\n" + progress_bar(float(score))


def render_events(state: SessionState) -> str:
    lines = state.events[-6:] or ["(event log empty)"]
    return box("Event log", lines)


def render_dashboard(ap: LabAccessPoint, state: SessionState, menu: bool = True) -> str:
    chunks: List[str] = [
        render_header(),
        "",
        render_ap_panel(ap),
        "",
        render_users(ap),
        "",
        render_findings(ap),
        "",
        render_events(state),
        "",
    ]
    if menu:
        chunks.append(hline())
        chunks.append(green("[M] MONITOR") + "  " + yellow("[A] ASSESS") + "  " + red("[X] STOP"))
        chunks.append(gray("[1] Lab AP   [2] Show users   [3] Remove lab client"))
        chunks.append(gray("[R] Reset lab table   [B] Blocked modules   [Q] Quit"))
        chunks.append(hline())
        chunks.append(gray("Remove = edit JSON only. No deauth frames."))
    return "\n".join(chunks)


def render_cli_status(state: SessionState) -> str:
    return "\n".join(
        [
            APP_NAME,
            "--------------------",
            "Test: Wi-Fi simulation",
            "AP: %s" % state.ap_ssid,
            "Status: %s" % state.status,
            "Events: %d" % state.stats.events,
            "Findings: %d" % state.stats.findings,
            "High: %d" % state.stats.high,
            "Sim disconnects: %d" % state.stats.sim_disconnects,
            "Mode: LOCAL SIMULATION ONLY",
        ]
    )


def render_blocked() -> str:
    return "\n".join(
        [
            cyan(APP_NAME + " — blocked (on purpose)"),
            gray("These are not available and will not be added:"),
            blocked_list(),
        ]
    )
