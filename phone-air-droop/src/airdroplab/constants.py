"""Constants, paths, and ANSI theme for Taha2Dev AirDropLab."""

from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "Taha2Dev AirDropLab"
APP_TAGLINE = "SIMULATION / AUTHORIZED TEST LAB"
VERSION = "1.0.0"

# Never advertise real AirDrop capabilities.
MODE_LABEL = "LOCAL SIMULATION ONLY"
TRANSPORT_LABEL = "AirDrop / BLE / AWDL: disabled"

HOME = Path(os.path.expanduser("~"))
ROOT = Path(os.environ.get("AIRDROPLAB_ROOT", str(Path(__file__).resolve().parents[2])))
SAMPLES_DIR = ROOT / "samples"

DEFAULT_SENDER = "Taha2Dev Lab (local)"
DEFAULT_ATTEMPTS = 10
DEFAULT_DELAY_SEC = 5
DEFAULT_TIMEOUT_SEC = 30
MIN_ATTEMPTS = 1
MAX_ATTEMPTS = 50
MIN_DELAY = 1
MAX_DELAY = 120
MIN_TIMEOUT = 3
MAX_TIMEOUT = 180

# Serial-only. No parallel "blast" mode exists on purpose.
MAX_PARALLEL = 1

STATUS_IDLE = "IDLE"
STATUS_CONFIRMING = "CONFIRMING"
STATUS_SENDING = "SENDING"
STATUS_WAITING = "WAITING"
STATUS_DECISION = "DECISION"
STATUS_DELAY = "DELAY"
STATUS_PAUSED = "PAUSED"
STATUS_STOPPED = "STOPPED"
STATUS_COMPLETE = "COMPLETE"
STATUS_FAILED = "FAILED"

RESULT_ACCEPTED = "ACCEPTED"
RESULT_REJECTED = "REJECTED"
RESULT_TIMEOUT = "TIMEOUT"
RESULT_FAILED = "FAILED"

# Dark cybersecurity palette (ANSI)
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
BG_BLACK = "\033[40m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J\033[H"

BANNER_WIDTH = 36
