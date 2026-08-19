"""Local JSON state for WiFiLab."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from taha2dev.catalog import clone_defaults
from taha2dev.models import LabAccessPoint, SessionState


def data_dir() -> Path:
    home = Path(os.path.expanduser("~"))
    return Path(os.environ.get("TAHA2DEV_HOME", str(home / ".taha2dev")))


def session_file() -> Path:
    return data_dir() / "session.json"


def control_file() -> Path:
    return data_dir() / "control.json"


def aps_file() -> Path:
    return data_dir() / "lab_aps.json"


def history_file() -> Path:
    return data_dir() / "history.json"


def log_dir() -> Path:
    return data_dir() / "logs"


def ensure_dirs() -> None:
    data_dir().mkdir(parents=True, exist_ok=True)
    log_dir().mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, payload: Any) -> None:
    ensure_dirs()
    fd, tmp_name = tempfile.mkstemp(prefix="taha2dev-", suffix=".tmp", dir=str(path.parent))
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


def load_aps() -> List[LabAccessPoint]:
    ensure_dirs()
    raw = read_json(aps_file(), None)
    if not raw:
        aps = clone_defaults()
        save_aps(aps)
        return aps
    return [LabAccessPoint.from_dict(item) for item in raw]


def save_aps(aps: List[LabAccessPoint]) -> None:
    write_json(aps_file(), [ap.to_dict() for ap in aps])


def reset_aps() -> List[LabAccessPoint]:
    aps = clone_defaults()
    save_aps(aps)
    return aps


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


def write_control(action: str) -> None:
    write_json(control_file(), {"action": action})


def read_control() -> str:
    raw = read_json(control_file(), {})
    if not isinstance(raw, dict):
        return ""
    return str(raw.get("action") or "")


def clear_control() -> None:
    write_json(control_file(), {"action": ""})


def append_history(record: Dict[str, Any]) -> None:
    rows = read_json(history_file(), [])
    if not isinstance(rows, list):
        rows = []
    rows.append(record)
    write_json(history_file(), rows[-200:])
