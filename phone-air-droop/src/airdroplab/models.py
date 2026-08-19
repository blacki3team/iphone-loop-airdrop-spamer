"""Data models for the local AirDrop simulation lab."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class DeviceProfile:
    """Named local profile — not a discovered phone."""

    id: str
    name: str
    note: str = "Authorized local test session"
    authorized: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DeviceProfile":
        return cls(
            id=str(data.get("id", "")),
            name=str(data.get("name", "Unnamed")),
            note=str(data.get("note", "")),
            authorized=bool(data.get("authorized", False)),
        )


@dataclass
class TestFile:
    path: str
    name: str
    size_bytes: int
    exists: bool = True

    def size_label(self) -> str:
        size = float(self.size_bytes)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024 or unit == "GB":
                if unit == "B":
                    return "%d B" % int(size)
                return "%.1f %s" % (size, unit)
            size /= 1024.0
        return "%d B" % self.size_bytes

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TestFile":
        return cls(
            path=str(data.get("path", "")),
            name=str(data.get("name", "")),
            size_bytes=int(data.get("size_bytes", 0)),
            exists=bool(data.get("exists", True)),
        )


@dataclass
class AttemptRecord:
    index: int
    result: str
    started_at: str
    ended_at: str
    response_ms: Optional[int]
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AttemptRecord":
        ms = data.get("response_ms")
        return cls(
            index=int(data.get("index", 0)),
            result=str(data.get("result", "")),
            started_at=str(data.get("started_at", "")),
            ended_at=str(data.get("ended_at", "")),
            response_ms=int(ms) if ms is not None else None,
            note=str(data.get("note", "")),
        )


@dataclass
class LabStats:
    total: int = 0
    accepted: int = 0
    rejected: int = 0
    timeout: int = 0
    failed: int = 0
    response_ms_sum: int = 0
    response_samples: int = 0

    @property
    def average_response_ms(self) -> Optional[float]:
        if self.response_samples <= 0:
            return None
        return self.response_ms_sum / float(self.response_samples)

    @property
    def completion_pct(self) -> float:
        if self.total <= 0:
            return 0.0
        done = self.accepted + self.rejected + self.timeout + self.failed
        return min(100.0, 100.0 * done / float(self.total))

    def to_dict(self) -> Dict[str, Any]:
        avg = self.average_response_ms
        return {
            "total": self.total,
            "accepted": self.accepted,
            "rejected": self.rejected,
            "timeout": self.timeout,
            "failed": self.failed,
            "average_response_ms": None if avg is None else round(avg, 1),
            "completion_pct": round(self.completion_pct, 1),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabStats":
        return cls(
            total=int(data.get("total", 0)),
            accepted=int(data.get("accepted", 0)),
            rejected=int(data.get("rejected", 0)),
            timeout=int(data.get("timeout", 0)),
            failed=int(data.get("failed", 0)),
            response_ms_sum=int(data.get("response_ms_sum", 0)),
            response_samples=int(data.get("response_samples", 0)),
        )


@dataclass
class SessionState:
    session_id: str
    device_id: str
    device_name: str
    file_path: str
    file_name: str
    file_size: str
    attempts: int
    delay_sec: int
    timeout_sec: int
    current: int
    status: str
    last_result: str
    stats: LabStats = field(default_factory=LabStats)
    history: List[AttemptRecord] = field(default_factory=list)
    events: List[str] = field(default_factory=list)
    started_at: str = ""
    updated_at: str = ""
    authorized_ack: bool = False
    paused: bool = False
    stop_requested: bool = False
    pid: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["stats"] = self.stats.to_dict()
        payload["stats"]["response_ms_sum"] = self.stats.response_ms_sum
        payload["stats"]["response_samples"] = self.stats.response_samples
        payload["history"] = [h.to_dict() for h in self.history]
        return payload

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        stats_raw = data.get("stats") or {}
        history_raw = data.get("history") or []
        return cls(
            session_id=str(data.get("session_id", "")),
            device_id=str(data.get("device_id", "")),
            device_name=str(data.get("device_name", "")),
            file_path=str(data.get("file_path", "")),
            file_name=str(data.get("file_name", "")),
            file_size=str(data.get("file_size", "")),
            attempts=int(data.get("attempts", 0)),
            delay_sec=int(data.get("delay_sec", 0)),
            timeout_sec=int(data.get("timeout_sec", 0)),
            current=int(data.get("current", 0)),
            status=str(data.get("status", "IDLE")),
            last_result=str(data.get("last_result", "")),
            stats=LabStats.from_dict(stats_raw),
            history=[AttemptRecord.from_dict(x) for x in history_raw],
            events=list(data.get("events") or []),
            started_at=str(data.get("started_at", "")),
            updated_at=str(data.get("updated_at", "")),
            authorized_ack=bool(data.get("authorized_ack", False)),
            paused=bool(data.get("paused", False)),
            stop_requested=bool(data.get("stop_requested", False)),
            pid=data.get("pid"),
        )
