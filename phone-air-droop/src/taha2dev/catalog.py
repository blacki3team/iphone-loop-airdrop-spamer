"""Built-in authorized lab profiles (not a live AP scan)."""

from __future__ import annotations

from copy import deepcopy
from typing import List

from taha2dev.models import LabAccessPoint, LabClient


def default_lab_aps() -> List[LabAccessPoint]:
    home = LabAccessPoint(
        id="lab-home",
        ssid="Taha2Dev-Lab",
        note="Healthy home rehearsal profile (WPA3)",
        security="WPA3-Personal",
        wps_enabled=False,
        channel=6,
        rssi_dbm=-42,
        band="2.4 GHz",
        clients=[
            LabClient("c1", "Lab iPhone", "LA:B0:00:00:00:01", "phone", "192.168.50.12"),
            LabClient("c2", "Lab Laptop", "LA:B0:00:00:00:02", "laptop", "192.168.50.20"),
            LabClient("c3", "Lab Printer", "LA:B0:00:00:00:03", "printer", "192.168.50.40"),
        ],
    )
    guest = LabAccessPoint(
        id="lab-guest",
        ssid="Taha2Dev-Guest",
        note="Guest rehearsal profile with weak lab settings",
        security="WPA2-Personal",
        wps_enabled=True,
        channel=11,
        rssi_dbm=-61,
        band="2.4 GHz",
        clients=[
            LabClient("g1", "Guest Tablet (lab)", "LA:B0:00:00:10:01", "tablet", "192.168.60.15"),
            LabClient("g2", "Guest Phone (lab)", "LA:B0:00:00:10:02", "phone", "192.168.60.18"),
        ],
    )
    iot = LabAccessPoint(
        id="lab-iot",
        ssid="Taha2Dev-IoT",
        note="Legacy IoT rehearsal profile (intentionally weak)",
        security="Open (lab)",
        wps_enabled=False,
        channel=1,
        rssi_dbm=-74,
        band="2.4 GHz",
        clients=[
            LabClient("i1", "Lab Camera", "LA:B0:00:00:20:01", "camera", "192.168.70.8"),
            LabClient("i2", "Lab Plug", "LA:B0:00:00:20:02", "iot", "192.168.70.9"),
        ],
    )
    return [home, guest, iot]


def clone_defaults() -> List[LabAccessPoint]:
    return deepcopy(default_lab_aps())
