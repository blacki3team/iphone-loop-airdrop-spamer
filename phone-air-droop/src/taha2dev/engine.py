"""Local monitor simulation — generates lab events, never sniffs RF."""

from __future__ import annotations

import uuid
from typing import Callable, List, Optional

from taha2dev.constants import STATUS_COMPLETE, STATUS_MONITORING, STATUS_STOPPED
from taha2dev.hardening import assess_ap
from taha2dev.models import LabAccessPoint, LabStats, SessionState, utc_now_iso
from taha2dev.storage import append_history, clear_control, read_control, save_session

TickFn = Callable[[SessionState, str], None]
ShouldStopFn = Callable[[], bool]
SleepFn = Callable[[float], None]


def _monitor_script(ap: LabAccessPoint) -> List[str]:
    lines = [
        "Monitor start — local simulation, no packets captured",
        "Deauth / inject / handshake capture: not implemented",
        "Lab SSID %s | %s | ch %d | %d dBm" % (ap.ssid, ap.security, ap.channel, ap.rssi_dbm),
        "Associated lab clients: %d" % sum(1 for c in ap.clients if c.associated),
        "Beacon interval check (sim): OK",
        "Management-frame flood check (sim): none",
    ]
    if ap.wps_enabled:
        lines.append("ALERT (sim): WPS enabled on this lab profile — disable on real APs")
    if "open" in ap.security.lower():
        lines.append("ALERT (sim): open lab SSID — encrypt on real hardware")
    elif "wpa2" in ap.security.lower() and "wpa3" not in ap.security.lower():
        lines.append("WARN (sim): WPA2-only lab profile — plan WPA3")
    lines.append("Client association table is local JSON only")
    lines.append("Monitor tick complete")
    return lines


class MonitorEngine:
    def __init__(
        self,
        ap: LabAccessPoint,
        ticks: int,
        delay_sec: float,
        on_tick: Optional[TickFn] = None,
        should_stop: Optional[ShouldStopFn] = None,
        sleep_fn: SleepFn = lambda _s: None,
    ) -> None:
        self.ap = ap
        self.ticks = ticks
        self.delay_sec = delay_sec
        self.on_tick = on_tick or (lambda _s, _m: None)
        self.should_stop = should_stop or self._default_should_stop
        self.sleep_fn = sleep_fn
        self.state = SessionState(
            session_id="wifi-%s" % uuid.uuid4().hex[:8],
            ap_id=ap.id,
            ap_ssid=ap.ssid,
            status=STATUS_MONITORING,
            last_message="",
            started_at=utc_now_iso(),
            updated_at=utc_now_iso(),
            authorized_ack=True,
        )

    def _default_should_stop(self) -> bool:
        if read_control() == "stop":
            self.state.stop_requested = True
            return True
        return self.state.stop_requested

    def _event(self, message: str) -> None:
        self.state.events.append(message)
        self.state.events = self.state.events[-80:]
        self.state.last_message = message
        self.state.updated_at = utc_now_iso()
        self.state.stats.events += 1
        save_session(self.state)
        self.on_tick(self.state, message)

    def run(self) -> SessionState:
        clear_control()
        script = _monitor_script(self.ap)
        findings, _score = assess_ap(self.ap)
        self.state.findings = [f.to_dict() for f in findings]
        self.state.stats = LabStats(
            findings=len([f for f in findings if f.severity != "INFO"]),
            high=sum(1 for f in findings if f.severity == "HIGH"),
            medium=sum(1 for f in findings if f.severity == "MEDIUM"),
            low=sum(1 for f in findings if f.severity == "LOW"),
        )
        try:
            steps = script[: max(1, self.ticks)]
            for i, line in enumerate(steps, 1):
                if self.should_stop():
                    break
                self.state.status = STATUS_MONITORING
                self._event("[%d/%d] %s" % (i, len(steps), line))
                if i < len(steps):
                    self.sleep_fn(float(self.delay_sec))
            if self.state.stop_requested:
                self.state.status = STATUS_STOPPED
                self._event("Stopped by operator")
            else:
                self.state.status = STATUS_COMPLETE
                self._event("Simulation complete — no RF was used")
        except Exception as exc:
            self.state.status = "FAILED"
            self._event("Local error: %s" % exc)
        save_session(self.state)
        append_history(
            {
                "session_id": self.state.session_id,
                "ended_at": utc_now_iso(),
                "status": self.state.status,
                "ap_ssid": self.ap.ssid,
                "stats": self.state.stats.to_dict(),
            }
        )
        return self.state
