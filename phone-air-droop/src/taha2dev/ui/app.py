"""Interactive WiFiLab dashboard for iSH / Termux / Windows terminals."""

from __future__ import annotations

import sys
import time
from typing import List, Optional

from taha2dev.constants import DEFAULT_DELAY_SEC, DEFAULT_MONITOR_TICKS
from taha2dev.engine import MonitorEngine
from taha2dev.hardening import assess_ap
from taha2dev.models import LabAccessPoint, LabStats, SessionState
from taha2dev.safety import DISCLAIMER, confirm_authorized
from taha2dev.storage import load_aps, load_session, reset_aps, save_aps, write_control
from taha2dev.ui.ansi import clear_screen, cyan, gray, green, red, show_cursor, yellow
from taha2dev.ui.dashboard import (
    render_blocked,
    render_cli_status,
    render_dashboard,
    render_findings,
    render_users,
)


def _prompt(label: str) -> str:
    try:
        return input(label).strip()
    except EOFError:
        return ""


def _pick(title: str, labels: List[str]) -> Optional[int]:
    print(cyan(title))
    for i, label in enumerate(labels, 1):
        print("  %d) %s" % (i, label))
    print("  0) Cancel")
    raw = _prompt("> ")
    if raw in ("", "0"):
        return None
    try:
        idx = int(raw)
    except ValueError:
        return None
    if 1 <= idx <= len(labels):
        return idx - 1
    return None


def idle_state(ap: LabAccessPoint) -> SessionState:
    saved = load_session()
    if saved and saved.ap_id == ap.id:
        return saved
    return SessionState(
        session_id="idle",
        ap_id=ap.id,
        ap_ssid=ap.ssid,
        status="IDLE",
        last_message="",
        stats=LabStats(),
    )


class WifiApp:
    def __init__(self) -> None:
        self.aps = load_aps()
        if not self.aps:
            self.aps = reset_aps()
        self.ap = self.aps[0]
        self.ticks = DEFAULT_MONITOR_TICKS
        self.delay_sec = DEFAULT_DELAY_SEC

    def persist_aps(self) -> None:
        save_aps(self.aps)
        for item in self.aps:
            if item.id == self.ap.id:
                self.ap = item
                break

    def show(self) -> None:
        clear_screen()
        print(render_dashboard(self.ap, idle_state(self.ap), menu=True))

    def choose_ap(self) -> None:
        labels = ["%s — %s" % (ap.ssid, ap.security) for ap in self.aps]
        idx = _pick("Authorized lab APs (not a live scan)", labels)
        if idx is None:
            return
        self.ap = self.aps[idx]

    def show_users(self) -> None:
        print(render_users(self.ap))
        print(gray("These rows are local lab fixtures. Not Wi-Fi association from the air."))
        _prompt("Enter...")

    def remove_lab_client(self) -> None:
        associated = [c for c in self.ap.clients if c.associated]
        if not associated:
            print(yellow("No associated lab clients in this table."))
            _prompt("Enter...")
            return
        labels = ["%s (%s)" % (c.name, c.ip_label) for c in associated]
        idx = _pick("Remove from LAB TABLE only — no RF / no kick", labels)
        if idx is None:
            return
        print(red("This does NOT deauth or kick a real device."))
        print("Type REMOVE to edit the local table, or cancel.")
        if _prompt("> ").upper() != "REMOVE":
            print("Cancelled.")
            _prompt("Enter...")
            return
        associated[idx].associated = False
        self.persist_aps()
        state = idle_state(self.ap)
        state.stats.sim_disconnects += 1
        print(green("Removed from simulation: %s" % associated[idx].name))
        print(gray("No deauthentication frame was sent."))
        _prompt("Enter...")

    def run_assess(self, skip_confirm: bool = False, return_prompt: bool = True) -> None:
        clear_screen()
        print(yellow("=== ASSESS CONFIRMATION ==="))
        print(DISCLAIMER)
        print("Target: %s (lab profile)" % self.ap.ssid)
        if not skip_confirm and not confirm_authorized(input):
            print(red("Cancelled."))
            _prompt("Enter...")
            return
        print(render_findings(self.ap))
        findings, score = assess_ap(self.ap)
        print("")
        for item in findings:
            print("%s  %s" % (item.severity, item.title))
            print("   %s" % item.detail)
        print("")
        print(green("Lab score: %d/100" % score))
        print(gray("Checklist only. No WPS attack, no handshake, no crack."))
        if return_prompt:
            _prompt("Enter...")

    def run_monitor(self, skip_confirm: bool = False, return_prompt: bool = True) -> None:
        clear_screen()
        print(yellow("=== MONITOR CONFIRMATION ==="))
        print(DISCLAIMER)
        print("AP: %s | ticks: %d | delay: %ds" % (self.ap.ssid, self.ticks, self.delay_sec))
        if not skip_confirm and not confirm_authorized(input):
            print(red("Cancelled."))
            _prompt("Enter...")
            return

        def on_tick(state: SessionState, message: str) -> None:
            clear_screen()
            print(render_dashboard(self.ap, state, menu=False))
            print(gray(message))
            print(gray("Type nothing — wait, or run taha2dev stop in another session."))
            sys.stdout.flush()

        engine = MonitorEngine(
            ap=self.ap,
            ticks=self.ticks,
            delay_sec=self.delay_sec,
            on_tick=on_tick,
            sleep_fn=time.sleep,
        )
        try:
            final = engine.run()
            clear_screen()
            print(render_dashboard(self.ap, final, menu=False))
            print("")
            print(render_cli_status(final))
        except KeyboardInterrupt:
            write_control("stop")
            print(red("\nStopped."))
        show_cursor()
        if return_prompt:
            _prompt("Enter...")

    def loop(self) -> int:
        show_cursor()
        while True:
            self.show()
            choice = _prompt("> ").lower()
            if choice in ("q", "quit", "exit"):
                print("Bye.")
                return 0
            if choice in ("1",):
                self.choose_ap()
            elif choice in ("2", "u", "users"):
                self.show_users()
            elif choice in ("3", "k"):
                self.remove_lab_client()
            elif choice in ("m", "monitor"):
                self.run_monitor()
            elif choice in ("a", "assess"):
                self.run_assess()
            elif choice in ("x", "stop"):
                write_control("stop")
                print(yellow("Stop flag set for a running monitor."))
                _prompt("Enter...")
            elif choice in ("r", "reset"):
                self.aps = reset_aps()
                self.ap = self.aps[0]
                print(green("Lab tables restored."))
                _prompt("Enter...")
            elif choice in ("b", "blocked"):
                print(render_blocked())
                _prompt("Enter...")
            elif choice in ("h", "help", "?"):
                print_help()
                _prompt("Enter...")
            elif choice == "":
                continue
            else:
                print(gray("Unknown. Type H for help."))
                _prompt("Enter...")


def print_help() -> None:
    print(
        """
Taha2Dev WiFiLab — test tool (simulation)
----------------------------------------
taha2dev start       Dashboard (iPhone iSH / Android Termux / Windows)
taha2dev monitor     Simulated IDS-style event stream
taha2dev assess      Hardening checklist vs lab AP profile
taha2dev users       Show simulated lab clients
taha2dev status      Last session
taha2dev stop        Stop a running monitor
taha2dev blocked     List modules that will never ship
taha2dev reset       Restore default lab tables

Dashboard: 1 AP  2 users  3 remove-from-table  M monitor  A assess  Q quit

Not included: cracking, handshake capture, deauth, WPS attacks,
rogue AP, kicking real Wi-Fi users, neighbor scanning.
""".strip()
    )


def run_dashboard() -> int:
    return WifiApp().loop()
