"""JSON persistence under ~/.airdroplab (local only)."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from airdroplab.models import DeviceProfile, SessionState


def data_dir() -> Path:
    home = Path(os.path.expanduser("~"))
    return Path(os.environ.get("AIRDROPLAB_HOME", str(home / ".airdroplab")))


def session_file() -> Path:
    return data_dir() / "session.json"


def control_file() -> Path:
    return data_dir() / "control.json"


def history_file() -> Path:
    return data_dir() / "history.json"


def log_dir() -> Path:
    return data_dir() / "logs"


def devices_file() -> Path:
    return data_dir() / "devices.json"


def config_file() -> Path:
    return data_dir() / "config.json"


def ensure_dirs() -> None:
    data_dir().mkdir(parents=True, exist_ok=True)
    log_dir().mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, payload: Any) -> None:
    ensure_dirs()
    directory = path.parent
    fd, tmp_name = tempfile.mkstemp(prefix="airdroplab-", suffix=".tmp", dir=str(directory))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, str(path))
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def write_json(path: Path, payload: Any) -> None:
    _atomic_write(path, payload)


def default_devices() -> List[DeviceProfile]:
    return [
        DeviceProfile(
            id="local-iphone",
            name="This iPhone (iSH)",
            note="The device running this lab",
            authorized=True,
        ),
        DeviceProfile(
            id="lab-session-a",
            name="Lab Session A",
            note="Named authorized rehearsal profile",
            authorized=True,
        ),
        DeviceProfile(
            id="lab-session-b",
            name="Lab Session B",
            note="Named authorized rehearsal profile",
            authorized=True,
        ),
    ]


def load_devices() -> List[DeviceProfile]:
    ensure_dirs()
    raw = read_json(devices_file(), None)
    if not raw:
        devices = default_devices()
        save_devices(devices)
        return devices
    devices = [DeviceProfile.from_dict(item) for item in raw]
    return [d for d in devices if d.authorized]


def save_devices(devices: List[DeviceProfile]) -> None:
    write_json(devices_file(), [d.to_dict() for d in devices])


def save_session(state: SessionState) -> None:
    write_json(session_file(), state.to_dict())


def load_session() -> Optional[SessionState]:
    raw = read_json(session_file(), None)
    if not raw:
        return None
    try:
        return SessionState.from_dict(raw)
    except (TypeError, ValueError, KeyError):
        return None


def append_history(record: Dict[str, Any]) -> None:
    rows = read_json(history_file(), [])
    if not isinstance(rows, list):
        rows = []
    rows.append(record)
    write_json(history_file(), rows[-200:])


def load_history() -> List[Dict[str, Any]]:
    rows = read_json(history_file(), [])
    return rows if isinstance(rows, list) else []


def write_control(action: str) -> None:
    write_json(control_file(), {"action": action})


def read_control() -> str:
    raw = read_json(control_file(), {})
    if not isinstance(raw, dict):
        return ""
    return str(raw.get("action") or "")


def clear_control() -> None:
    write_json(control_file(), {"action": ""})


def load_config() -> Dict[str, Any]:
    defaults = {
        "attempts": 10,
        "delay_sec": 5,
        "timeout_sec": 30,
        "device_id": "local-iphone",
        "color": True,
    }
    raw = read_json(config_file(), {})
    if not isinstance(raw, dict):
        return defaults
    defaults.update(raw)
    return defaults


def save_config(config: Dict[str, Any]) -> None:
    write_json(config_file(), config)
