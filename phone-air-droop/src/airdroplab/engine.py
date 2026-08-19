"""Serial AirDrop-style simulation engine (local only, no network)."""

from __future__ import annotations

import os
import time
import uuid
from typing import Callable, Optional

from airdroplab.constants import (
    RESULT_ACCEPTED,
    RESULT_FAILED,
    RESULT_REJECTED,
    RESULT_TIMEOUT,
    STATUS_COMPLETE,
    STATUS_DELAY,
    STATUS_FAILED,
    STATUS_PAUSED,
    STATUS_SENDING,
    STATUS_STOPPED,
    STATUS_WAITING,
)
from airdroplab.logging_setup import build_logger
from airdroplab.models import AttemptRecord, DeviceProfile, LabStats, SessionState, TestFile, utc_now_iso
from airdroplab.safety import SafetyError, assert_local_only
from airdroplab.storage import append_history, clear_control, read_control, save_session

DecisionFn = Callable[[int, float], str]
TickFn = Callable[[SessionState, str], None]
ShouldStopFn = Callable[[], bool]


class SimulationEngine:
    """Runs a serial accept/reject/timeout rehearsal against a local prompt."""

    def __init__(
        self,
        device: DeviceProfile,
        test_file: TestFile,
        attempts: int,
        delay_sec: int,
        timeout_sec: int,
        on_tick: Optional[TickFn] = None,
        wait_decision: Optional[DecisionFn] = None,
        should_stop: Optional[ShouldStopFn] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        assert_local_only(attempts, delay_sec, timeout_sec)
        if not device.authorized:
            raise SafetyError("Device profile is not marked authorized.")
        if not test_file.exists:
            raise SafetyError("Test file not found: %s" % test_file.path)

        self.log = build_logger()
        self.sleep_fn = sleep_fn
        self.wait_decision = wait_decision or (lambda _i, _t: RESULT_TIMEOUT)
        self.on_tick = on_tick or (lambda _s, _m: None)
        self.should_stop = should_stop or self._default_should_stop
        self.state = SessionState(
            session_id="lab-%s" % uuid.uuid4().hex[:8],
            device_id=device.id,
            device_name=device.name,
            file_path=test_file.path,
            file_name=test_file.name,
            file_size=test_file.size_label(),
            attempts=attempts,
            delay_sec=delay_sec,
            timeout_sec=timeout_sec,
            current=0,
            status=STATUS_SENDING,
            last_result="",
            stats=LabStats(total=attempts),
            started_at=utc_now_iso(),
            updated_at=utc_now_iso(),
            authorized_ack=True,
            pid=os.getpid(),
        )

    def _default_should_stop(self) -> bool:
        action = read_control()
        if action == "stop":
            self.state.stop_requested = True
            return True
        if action == "pause":
            self.state.paused = True
        if action == "resume":
            self.state.paused = False
            clear_control()
        return self.state.stop_requested

    def _event(self, message: str) -> None:
        line = message
        self.state.events.append(line)
        self.state.events = self.state.events[-80:]
        self.state.updated_at = utc_now_iso()
        self.log.info(message)
        save_session(self.state)
        self.on_tick(self.state, line)

    def _wait_if_paused(self) -> bool:
        """Return False if stop was requested while paused."""
        while self.state.paused and not self.should_stop():
            self.state.status = STATUS_PAUSED
            self._event("Paused — type C then Enter to continue")
            self.sleep_fn(0.4)
            action = read_control()
            if action == "resume":
                self.state.paused = False
                clear_control()
                self._event("Resumed")
                break
            if action == "stop":
                self.state.stop_requested = True
                return False
        return not self.should_stop()

    def run(self) -> SessionState:
        clear_control()
        self._event(
            "Simulation started | file=%s | attempts=%d | delay=%ds | timeout=%ds"
            % (
                self.state.file_name,
                self.state.attempts,
                self.state.delay_sec,
                self.state.timeout_sec,
            )
        )
        try:
            for index in range(1, self.state.attempts + 1):
                if self.should_stop():
                    break
                if not self._wait_if_paused():
                    break
                self._run_attempt(index)
                if self.should_stop():
                    break
                if index < self.state.attempts:
                    self._delay_between()
            decided = (
                self.state.stats.accepted
                + self.state.stats.rejected
                + self.state.stats.timeout
                + self.state.stats.failed
            )
            if self.state.stop_requested or decided < self.state.attempts:
                self.state.status = STATUS_STOPPED
                self.state.stop_requested = True
                self._event("Stopped by operator")
            else:
                self.state.status = STATUS_COMPLETE
                self._event("Simulation complete")
        except Exception as exc:
            self.state.status = STATUS_FAILED
            self.state.stats.failed += 1
            self.state.last_result = RESULT_FAILED
            self._event("Local error: %s" % exc)
            self.log.exception("Simulation failed")
        save_session(self.state)
        append_history(
            {
                "session_id": self.state.session_id,
                "ended_at": utc_now_iso(),
                "status": self.state.status,
                "stats": self.state.stats.to_dict(),
                "file_name": self.state.file_name,
                "device_name": self.state.device_name,
            }
        )
        return self.state

    def _run_attempt(self, index: int) -> None:
        self.state.current = index
        started = time.time()
        started_iso = utc_now_iso()

        self.state.status = STATUS_SENDING
        self._event("Attempt %d / %d — Sending..." % (index, self.state.attempts))
        self.sleep_fn(0.6)

        if self.should_stop():
            return

        self.state.status = STATUS_WAITING
        self._event("Attempt %d / %d — Waiting for response..." % (index, self.state.attempts))
        self._event("Status: Waiting for user decision")

        result = self.wait_decision(index, float(self.state.timeout_sec))
        if self.should_stop() and result not in (
            RESULT_ACCEPTED,
            RESULT_REJECTED,
            RESULT_TIMEOUT,
        ):
            self._event("Attempt %d aborted (stop)" % index)
            return
        if result not in (RESULT_ACCEPTED, RESULT_REJECTED, RESULT_TIMEOUT, RESULT_FAILED):
            result = RESULT_FAILED

        ended = time.time()
        response_ms = int(max(0.0, (ended - started) * 1000))
        self._apply_result(index, result, started_iso, utc_now_iso(), response_ms)

    def _apply_result(
        self,
        index: int,
        result: str,
        started_iso: str,
        ended_iso: str,
        response_ms: int,
    ) -> None:
        stats = self.state.stats
        if result == RESULT_ACCEPTED:
            stats.accepted += 1
        elif result == RESULT_REJECTED:
            stats.rejected += 1
        elif result == RESULT_TIMEOUT:
            stats.timeout += 1
        else:
            stats.failed += 1
            result = RESULT_FAILED

        if result in (RESULT_ACCEPTED, RESULT_REJECTED, RESULT_TIMEOUT):
            stats.response_ms_sum += response_ms
            stats.response_samples += 1

        self.state.last_result = result
        record = AttemptRecord(
            index=index,
            result=result,
            started_at=started_iso,
            ended_at=ended_iso,
            response_ms=response_ms,
            note="simulated local decision",
        )
        self.state.history.append(record)
        self._event("Attempt %d / %d — %s (%d ms)" % (index, self.state.attempts, result, response_ms))

    def _delay_between(self) -> None:
        remaining = float(self.state.delay_sec)
        self.state.status = STATUS_DELAY
        self._event("Delay %ds before next attempt" % self.state.delay_sec)
        while remaining > 0:
            if self.should_stop():
                return
            if self.state.paused:
                if not self._wait_if_paused():
                    return
            step = 1.0 if remaining >= 1 else remaining
            self.sleep_fn(step)
            remaining -= step
            self.state.updated_at = utc_now_iso()
            save_session(self.state)
            self.on_tick(self.state, "Delay remaining: %ds" % max(0, int(remaining)))
