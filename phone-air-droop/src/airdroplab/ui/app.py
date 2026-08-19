"""Interactive dashboard loop for iSH (touch + Enter)."""

from __future__ import annotations

import sys
from typing import List, Optional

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
    RESULT_FAILED,
)
from airdroplab.engine import SimulationEngine
from airdroplab.files import inspect_file, list_sample_files, pick_default_file
from airdroplab.models import DeviceProfile, SessionState, TestFile
from airdroplab.safety import DISCLAIMER, confirm_authorized
from airdroplab.storage import (
    clear_control,
    default_devices,
    load_config,
    load_devices,
    save_config,
    write_control,
)
from airdroplab.ui.ansi import clear_screen, cyan, gray, green, red, show_cursor, yellow
from airdroplab.ui.dashboard import render_cli_status, render_dashboard, render_idle_menu
from airdroplab.ui.incoming import show_result_flash, wait_for_user_decision
from airdroplab.ui.inputwait import drain_command


def _prompt(label: str) -> str:
    try:
        return input(label).strip()
    except EOFError:
        return ""


def _pick_from_list(title: str, labels: List[str]) -> Optional[int]:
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


def _ask_int(label: str, current: int, lo: int, hi: int) -> int:
    raw = _prompt("%s [%d] (%d-%d): " % (label, current, lo, hi))
    if not raw:
        return current
    try:
        value = int(raw)
    except ValueError:
        print(red("Not a number."))
        return current
    if value < lo or value > hi:
        print(red("Out of range."))
        return current
    return value


class DashboardApp:
    def __init__(self) -> None:
        cfg = load_config()
        self.devices = load_devices() or default_devices()
        self.device = self._device_by_id(str(cfg.get("device_id") or "local-iphone")) or self.devices[0]
        default_file = pick_default_file()
        self.test_file: Optional[TestFile] = default_file
        self.attempts = int(cfg.get("attempts") or DEFAULT_ATTEMPTS)
        self.delay_sec = int(cfg.get("delay_sec") or DEFAULT_DELAY_SEC)
        self.timeout_sec = int(cfg.get("timeout_sec") or DEFAULT_TIMEOUT_SEC)
        self._running_engine: Optional[SimulationEngine] = None

    def _device_by_id(self, device_id: str) -> Optional[DeviceProfile]:
        for device in self.devices:
            if device.id == device_id:
                return device
        return None

    def _persist(self) -> None:
        save_config(
            {
                "attempts": self.attempts,
                "delay_sec": self.delay_sec,
                "timeout_sec": self.timeout_sec,
                "device_id": self.device.id,
                "color": True,
            }
        )

    def _file_name(self) -> str:
        if self.test_file:
            return self.test_file.name
        return "(none)"

    def show_idle(self) -> None:
        clear_screen()
        print(
            render_idle_menu(
                self.device.name,
                self._file_name(),
                self.attempts,
                self.delay_sec,
                self.timeout_sec,
            )
        )
        print(gray("SIMULATION ONLY — no AirDrop traffic"))

    def choose_device(self) -> None:
        labels = ["%s — %s" % (d.name, d.note) for d in self.devices]
        idx = _pick_from_list("Authorized local sessions", labels)
        if idx is None:
            return
        self.device = self.devices[idx]
        self._persist()

    def choose_file(self) -> None:
        samples = list_sample_files()
        labels = ["%s (%s)" % (f.name, f.size_label()) for f in samples]
        labels.append("Enter a path I own...")
        idx = _pick_from_list("Test file (local disk only)", labels)
        if idx is None:
            return
        if idx == len(samples):
            path = _prompt("Path: ")
            if not path:
                return
            chosen = inspect_file(path)
        else:
            chosen = samples[idx]
        if not chosen.exists:
            print(red("File not found (lab will not start until you pick a real file)."))
            _prompt("Enter to continue...")
            return
        self.test_file = chosen

    def run_test(self, skip_confirm: bool = False, return_prompt: bool = True) -> None:
        if not self.test_file or not self.test_file.exists:
            print(red("Select a test file first."))
            _prompt("Enter to continue...")
            return

        clear_screen()
        print(yellow("=== START CONFIRMATION ==="))
        print(DISCLAIMER)
        print("")
        print("Session : %s" % self.device.name)
        print("File    : %s" % self.test_file.name)
        print("Attempts: %d" % self.attempts)
        print("Delay   : %ds" % self.delay_sec)
        print("Timeout : %ds" % self.timeout_sec)
        print("")
        if not skip_confirm:
            if not confirm_authorized(input):
                print(red("Cancelled. Type AUTHORIZED next time to start."))
                _prompt("Enter to return...")
                return

        engine = SimulationEngine(
            device=self.device,
            test_file=self.test_file,
            attempts=self.attempts,
            delay_sec=self.delay_sec,
            timeout_sec=self.timeout_sec,
            on_tick=self._on_tick,
            wait_decision=self._wait_decision,
        )
        self._running_engine = engine
        try:
            final = engine.run()
            clear_screen()
            print(render_dashboard(final, extra_status="Status: %s" % final.status, menu=False))
            print("")
            print(render_cli_status(final))
            print("")
            print(green("Done.") if final.status == "COMPLETE" else yellow("Ended: %s" % final.status))
        except KeyboardInterrupt:
            write_control("stop")
            print(red("\nStopped (Ctrl+C)."))
        finally:
            self._running_engine = None
            clear_control()
            show_cursor()
            if return_prompt:
                _prompt("Enter to return to dashboard...")

    def _on_tick(self, state: SessionState, message: str) -> None:
        command = drain_command()
        if command == "__STOP__":
            write_control("stop")
            state.stop_requested = True
        elif command == "__PAUSE__":
            write_control("pause")
            state.paused = True
        elif command == "__RESUME__":
            write_control("resume")
            state.paused = False
        if state.status in ("WAITING",):
            return
        clear_screen()
        extra = "Status: %s" % state.status
        print(render_dashboard(state, extra_status=extra, menu=False))
        print(gray("[P]+Enter pause   [C]+Enter continue   [X]+Enter stop"))
        print(gray(message))
        sys.stdout.flush()

    def _wait_decision(self, index: int, timeout_sec: float) -> str:
        engine = self._running_engine
        if engine is None:
            return RESULT_FAILED
        result = wait_for_user_decision(engine.state, timeout_sec)
        show_result_flash(result)
        return result

    def loop(self) -> int:
        show_cursor()
        while True:
            self.show_idle()
            choice = _prompt("> ").lower()
            if choice in ("q", "quit", "exit"):
                print("Bye.")
                return 0
            if choice in ("s", "start", ""):
                # Empty enter on idle does nothing; S starts.
                if choice == "":
                    continue
                self.run_test()
            elif choice in ("1", "d", "device"):
                self.choose_device()
            elif choice in ("2", "f", "file"):
                self.choose_file()
            elif choice in ("3", "a"):
                self.attempts = _ask_int("Attempts", self.attempts, MIN_ATTEMPTS, MAX_ATTEMPTS)
                self._persist()
            elif choice in ("4",):
                self.delay_sec = _ask_int("Delay seconds", self.delay_sec, MIN_DELAY, MAX_DELAY)
                self._persist()
            elif choice in ("5", "t"):
                self.timeout_sec = _ask_int("Timeout seconds", self.timeout_sec, MIN_TIMEOUT, MAX_TIMEOUT)
                self._persist()
            elif choice in ("p", "pause"):
                print(yellow("Nothing running. Start a test first."))
                _prompt("Enter...")
            elif choice in ("x", "stop"):
                write_control("stop")
                print(yellow("Stop flag set for any running lab process."))
                _prompt("Enter...")
            elif choice in ("h", "help", "?"):
                print_help()
                _prompt("Enter...")
            else:
                print(gray("Unknown command. Type H for help."))
                _prompt("Enter...")


def print_help() -> None:
    print(
        """
Taha2Dev AirDropLab — iSH commands
----------------------------------
start / S     Open dashboard or start from CLI
test          Run with flags (see airdroplab help)
status        Show last / live session
stop          Request stop of a running test
devices       List authorized local profiles
history       Show saved simulation history

Dashboard keys (then Enter):
  S start   P pause   X stop   Q quit
  1 device  2 file    3 attempts  4 delay  5 timeout

Incoming transfer (simulation):
  A accept  R reject  (wait = TIMEOUT)

This lab never uses real AirDrop.
""".strip()
    )


def run_dashboard() -> int:
    return DashboardApp().loop()
