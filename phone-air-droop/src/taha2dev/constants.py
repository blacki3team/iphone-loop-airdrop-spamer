"""Constants for Taha2Dev WiFiLab (local simulation)."""

from __future__ import annotations

APP_NAME = "Taha2Dev WiFiLab"
APP_TAGLINE = "SIMULATION / AUTHORIZED WIFI TEST LAB"
VERSION = "1.0.0"
MODE_LABEL = "LOCAL SIMULATION ONLY"
RADIO_LABEL = "Radio / monitor / inject / deauth: disabled"

DEFAULT_MONITOR_TICKS = 8
MAX_MONITOR_TICKS = 30
MIN_MONITOR_TICKS = 3
DEFAULT_DELAY_SEC = 2

STATUS_IDLE = "IDLE"
STATUS_MONITORING = "MONITORING"
STATUS_ASSESSING = "ASSESSING"
STATUS_STOPPED = "STOPPED"
STATUS_COMPLETE = "COMPLETE"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
FG_CYAN = "\033[96m"
FG_GREEN = "\033[92m"
FG_RED = "\033[91m"
FG_YELLOW = "\033[93m"
FG_MAGENTA = "\033[95m"
FG_WHITE = "\033[97m"
FG_GRAY = "\033[90m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J\033[H"

# Features that must never be implemented against a live radio.
BLOCKED_MODULES = (
    "Wi-Fi password cracking",
    "WPA handshake capture from the air",
    "Packet injection / deauthentication",
    "Kick a real associated client",
    "WPS PIN / Pixie-Dust attacks",
    "Rogue / evil-twin access point",
    "Neighbor AP scanning",
    "Raw packet capture of other people",
)
