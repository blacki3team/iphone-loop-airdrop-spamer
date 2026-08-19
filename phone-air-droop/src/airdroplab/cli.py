"""Command-line interface for Taha2Dev AirDropLab."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from airdroplab import __app_name__, __version__
from airdroplab.constants import (
    DEFAULT_ATTEMPTS,
    DEFAULT_DELAY_SEC,
    DEFAULT_TIMEOUT_SEC,
    MAX_ATTEMPTS,
    MAX_DELAY,
    MAX_TIMEOUT,
    MIN_ATTEMPTS,
    MIN_DELAY,
    MIN_TIMEOUT,
)
from airdroplab.files import inspect_file, pick_default_file
from airdroplab.safety import SafetyError, banner_lines
from airdroplab.storage import load_devices, load_history, load_session, write_control
from airdroplab.ui.ansi import cyan, gray, red, yellow
from airdroplab.ui.app import DashboardApp, print_help, run_dashboard
from airdroplab.ui.dashboard import render_cli_status


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="airdroplab",
        description="%s — local AirDrop-style simulation for iSH. "
        "Does not use Apple AirDrop or scan nearby devices." % __app_name__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  airdroplab test --attempts 10 --delay 5 --timeout 30",
    )
    parser.add_argument("--version", action="version", version="%s %s" % (__app_name__, __version__))
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("start", help="Open the iPhone iSH dashboard")
    sub.add_parser("status", help="Print live / last session status")
    sub.add_parser("stop", help="Request stop of a running simulation")
    sub.add_parser("devices", help="List authorized local test sessions")
    sub.add_parser("history", help="Show recent simulation history")
    sub.add_parser("help", help="Show command help")

    test = sub.add_parser("test", help="Run a configured local simulation")
    test.add_argument("--attempts", type=int, default=DEFAULT_ATTEMPTS)
    test.add_argument("--delay", type=int, default=DEFAULT_DELAY_SEC, help="Seconds between attempts")
    test.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="Seconds to wait for A/R")
    test.add_argument("--file", dest="file_path", default="", help="Local test file path")
    test.add_argument("--device", dest="device_id", default="", help="Local profile id")
    test.add_argument("--yes", action="store_true", help="Skip AUTHORIZED prompt (still local-only)")
    return parser


def cmd_status() -> int:
    for line in banner_lines():
        print(line)
    state = load_session()
    if not state:
        print("Status: IDLE")
        print("No simulation has been run yet.")
        return 0
    print(render_cli_status(state))
    return 0


def cmd_stop() -> int:
    write_control("stop")
    print(__app_name__)
    print("--------------------")
    print("Stop requested.")
    print("The running lab will halt after the current wait/delay.")
    print("Status: STOPPING")
    return 0


def cmd_devices() -> int:
    print(cyan("Authorized local test sessions"))
    print(gray("These are named profiles on this iPhone — not discovered devices."))
    for device in load_devices():
        print("  - %s  [%s]" % (device.name, device.id))
        print("    %s" % device.note)
    return 0


def cmd_history() -> int:
    rows = load_history()
    print(cyan("Simulation history (local)"))
    if not rows:
        print("(empty)")
        return 0
    for row in rows[-15:]:
        stats = row.get("stats") or {}
        print(
            "  %s  %s  acc=%s rej=%s to=%s  %s"
            % (
                row.get("ended_at", ""),
                row.get("status", ""),
                stats.get("accepted", 0),
                stats.get("rejected", 0),
                stats.get("timeout", 0),
                row.get("file_name", ""),
            )
        )
    return 0


def _validate_bounds(attempts: int, delay: int, timeout: int) -> None:
    if not (MIN_ATTEMPTS <= attempts <= MAX_ATTEMPTS):
        raise SafetyError("Attempts must be %d–%d." % (MIN_ATTEMPTS, MAX_ATTEMPTS))
    if not (MIN_DELAY <= delay <= MAX_DELAY):
        raise SafetyError("Delay must be %d–%d seconds." % (MIN_DELAY, MAX_DELAY))
    if not (MIN_TIMEOUT <= timeout <= MAX_TIMEOUT):
        raise SafetyError("Timeout must be %d–%d seconds." % (MIN_TIMEOUT, MAX_TIMEOUT))


def cmd_test(args: argparse.Namespace) -> int:
    app = DashboardApp()
    _validate_bounds(args.attempts, args.delay, args.timeout)
    app.attempts = args.attempts
    app.delay_sec = args.delay
    app.timeout_sec = args.timeout

    if args.device_id:
        match = app._device_by_id(args.device_id)
        if not match:
            print(red("Unknown local profile id. Use: airdroplab devices"))
            return 2
        app.device = match

    if args.file_path:
        chosen = inspect_file(args.file_path)
        if not chosen.exists:
            print(red("Test file not found: %s" % args.file_path))
            return 2
        app.test_file = chosen
    elif not app.test_file:
        app.test_file = pick_default_file()

    if not app.test_file:
        print(red("No test file. Put a file in samples/ or pass --file."))
        return 2

    print(__app_name__)
    print("--------------------")
    print("Test: AirDrop Simulation")
    print("Attempts: %d" % app.attempts)
    print("Delay: %ds" % app.delay_sec)
    print("Timeout: %ds" % app.timeout_sec)
    print("File: %s" % app.test_file.name)
    print("Mode: LOCAL SIMULATION ONLY")
    print("")

    skip = bool(args.yes)
    if skip:
        print(yellow("Confirmation skipped (--yes). Still local simulation only."))
    app.run_test(skip_confirm=skip, return_prompt=False)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = _parser()
    if not argv:
        return run_dashboard()
    args = parser.parse_args(argv)
    command = args.command or "start"
    try:
        if command in ("start",):
            return run_dashboard()
        if command == "status":
            return cmd_status()
        if command == "stop":
            return cmd_stop()
        if command == "devices":
            return cmd_devices()
        if command == "history":
            return cmd_history()
        if command == "help":
            print_help()
            print("")
            parser.print_help()
            return 0
        if command == "test":
            return cmd_test(args)
        parser.print_help()
        return 2
    except SafetyError as exc:
        print(red("Safety: %s" % exc))
        return 2
    except KeyboardInterrupt:
        print(red("\nStopped."))
        return 130
