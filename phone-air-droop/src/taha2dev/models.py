"""Lab models — virtual APs and clients, not discovered devices."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class LabClient:
    id: str
    name: str
    mac_label: str
    role: str
    ip_label: str
    associated: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabClient":
        return cls(
            id=str(data.get("id", "")),
            name=str(data.get("name", "")),
            mac_label=str(data.get("mac_label", "")),
            role=str(data.get("role", "")),
            ip_label=str(data.get("ip_label", "")),
            associated=bool(data.get("associated", True)),
        )


@dataclass
class LabAccessPoint:
    id: str
    ssid: str
    note: str
    security: str
    wps_enabled: bool
    channel: int
    rssi_dbm: int
    band: str
    authorized: bool = True
    clients: List[LabClient] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["clients"] = [c.to_dict() for c in self.clients]
        return payload

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabAccessPoint":
        clients = [LabClient.from_dict(x) for x in (data.get("clients") or [])]
        return cls(
            id=str(data.get("id", "")),
            ssid=str(data.get("ssid", "")),
            note=str(data.get("note", "")),
            security=str(data.get("security", "")),
            wps_enabled=bool(data.get("wps_enabled", False)),
            channel=int(data.get("channel", 0)),
            rssi_dbm=int(data.get("rssi_dbm", 0)),
            band=str(data.get("band", "2.4 GHz")),
            authorized=bool(data.get("authorized", True)),
            clients=clients,
        )


@dataclass
class Finding:
    severity: str
    title: str
    detail: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LabStats:
    findings: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    events: int = 0
    sim_disconnects: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LabStats":
        return cls(
            findings=int(data.get("findings", 0)),
            high=int(data.get("high", 0)),
            medium=int(data.get("medium", 0)),
            low=int(data.get("low", 0)),
            events=int(data.get("events", 0)),
            sim_disconnects=int(data.get("sim_disconnects", 0)),
        )


@dataclass
class SessionState:
    session_id: str
    ap_id: str
    ap_ssid: str
    status: str
    last_message: str
    stats: LabStats = field(default_factory=LabStats)
    events: List[str] = field(default_factory=list)
    findings: List[Dict[str, Any]] = field(default_factory=list)
    started_at: str = ""
    updated_at: str = ""
    authorized_ack: bool = False
    stop_requested: bool = False

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["stats"] = self.stats.to_dict()
        return payload

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        return cls(
            session_id=str(data.get("session_id", "")),
            ap_id=str(data.get("ap_id", "")),
            ap_ssid=str(data.get("ap_ssid", "")),
            status=str(data.get("status", "IDLE")),
            last_message=str(data.get("last_message", "")),
            stats=LabStats.from_dict(data.get("stats") or {}),
            events=list(data.get("events") or []),
            findings=list(data.get("findings") or []),
            started_at=str(data.get("started_at", "")),
            updated_at=str(data.get("updated_at", "")),
            authorized_ack=bool(data.get("authorized_ack", False)),
            stop_requested=bool(data.get("stop_requested", False)),
        )
