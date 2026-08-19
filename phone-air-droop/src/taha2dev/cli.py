"""CLI for Taha2Dev WiFiLab."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from taha2dev import __app_name__, __version__
from taha2dev.constants import DEFAULT_DELAY_SEC, DEFAULT_MONITOR_TICKS, MAX_MONITOR_TICKS, MIN_MONITOR_TICKS
from taha2dev.safety import SafetyError, banner_lines
from taha2dev.storage import load_session, reset_aps, write_control
from taha2dev.ui.ansi import cyan, gray, red, yellow
from taha2dev.ui.app import WifiApp, print_help, run_dashboard
from taha2dev.ui.dashboard import render_blocked, render_cli_status, render_users


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taha2dev",
        description="%s — local Wi-Fi rehearsal. No radio attacks, no cracking, "
        "no kicking real users." % __app_name__,
    )
    parser.add_argument("--version", action="version", version="%s %s" % (__app_name__, __version__))
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("start", help="Open the test-lab dashboard")
    sub.add_parser("status", help="Show last simulation status")
    sub.add_parser("stop", help="Stop a running monitor simulation")
    sub.add_parser("users", help="Show simulated lab clients")
    sub.add_parser("blocked", help="Show modules that are intentionally unavailable")
    sub.add_parser("reset", help="Restore default lab AP/client tables")
    sub.add_parser("help", help="Show help")
    assess = sub.add_parser("assess", help="Run hardening checklist on the selected lab AP")
    assess.add_argument("--ap", default="")
    assess.add_argument("--yes", action="store_true")

    monitor = sub.add_parser("monitor", help="Run simulated monitor/IDS events")
    monitor.add_argument("--ticks", type=int, default=DEFAULT_MONITOR_TICKS)
    monitor.add_argument("--delay", type=int, default=DEFAULT_DELAY_SEC)
    monitor.add_argument("--ap", default="", help="Lab AP id: lab-home | lab-guest | lab-iot")
    monitor.add_argument("--yes", action="store_true")
    return parser


def cmd_status() -> int:
    for line in banner_lines():
        print(line)
    state = load_session()
    if not state:
        print("Status: IDLE")
        print("No Wi-Fi simulation has been run yet.")
        return 0
    print(render_cli_status(state))
    return 0


def cmd_stop() -> int:
    write_control("stop")
    print(__app_name__)
    print("--------------------")
    print("Stop requested for the local monitor simulation.")
    return 0


def cmd_users() -> int:
    app = WifiApp()
    print(cyan("Lab users (simulated)"))
    print(gray("Not a live association dump. Not a kick tool."))
    print(render_users(app.ap))
    return 0


def cmd_monitor(args: argparse.Namespace) -> int:
    ticks = int(args.ticks)
    if ticks < MIN_MONITOR_TICKS or ticks > MAX_MONITOR_TICKS:
        raise SafetyError("Ticks must be %d–%d." % (MIN_MONITOR_TICKS, MAX_MONITOR_TICKS))
    app = WifiApp()
    if args.ap:
        match = next((ap for ap in app.aps if ap.id == args.ap or ap.ssid == args.ap), None)
        if not match:
            print(red("Unknown lab AP. Use lab-home, lab-guest, or lab-iot."))
            return 2
        app.ap = match
    app.ticks = ticks
    app.delay_sec = max(1, int(args.delay))
    app.run_monitor(skip_confirm=bool(args.yes), return_prompt=False)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = _parser()
    if not argv:
        return run_dashboard()
    args = parser.parse_args(argv)
    command = args.command or "start"
    try:
        if command == "start":
            return run_dashboard()
        if command == "status":
            return cmd_status()
        if command == "stop":
            return cmd_stop()
        if command == "users":
            return cmd_users()
        if command == "blocked":
            print(render_blocked())
            return 0
        if command == "reset":
            reset_aps()
            print(yellow("Lab tables restored to defaults."))
            return 0
        if command == "help":
            print_help()
            print("")
            parser.print_help()
            return 0
        if command == "assess":
            app = WifiApp()
            if getattr(args, "ap", ""):
                match = next((ap for ap in app.aps if ap.id == args.ap or ap.ssid == args.ap), None)
                if not match:
                    print(red("Unknown lab AP. Use lab-home, lab-guest, or lab-iot."))
                    return 2
                app.ap = match
            app.run_assess(skip_confirm=bool(getattr(args, "yes", False)), return_prompt=False)
            return 0
        if command == "monitor":
            return cmd_monitor(args)
        parser.print_help()
        return 2
    except SafetyError as exc:
        print(red("Safety: %s" % exc))
        return 2
    except KeyboardInterrupt:
        print(red("\nStopped."))
        return 130
