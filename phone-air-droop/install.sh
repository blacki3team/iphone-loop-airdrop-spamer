#!/bin/sh
# Taha2Dev AirDropLab — iSH / Alpine installer
# Local simulation only. No AirDrop, no device scanning.

set -e

echo "Taha2Dev lab installer (AirDropLab + WiFiLab)"
echo "SIMULATION / AUTHORIZED LAB"
echo "----------------------------"

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 not found. Installing with apk (iSH / Alpine)..."
  if command -v apk >/dev/null 2>&1; then
    apk update
    apk add python3
  else
    echo "ERROR: apk not found. Install python3 manually, then re-run."
    exit 1
  fi
fi

python3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)" \
  || {
    echo "ERROR: Python 3.8+ is required."
    python3 --version
    exit 1
  }

chmod +x "$ROOT/airdroplab" "$ROOT/taha2dev" "$ROOT/tests/run_tests.sh" 2>/dev/null || true

mkdir -p "$HOME/bin" /usr/local/bin 2>/dev/null || mkdir -p "$HOME/bin"

link_one() {
  src="$1"
  dest="$2"
  if ln -sf "$src" "$dest" 2>/dev/null; then
    echo "Linked $dest"
    return 0
  fi
  return 1
}

linked=0
link_one "$ROOT/airdroplab" /usr/local/bin/airdroplab && linked=1
link_one "$ROOT/airdroplab" "$HOME/bin/airdroplab" && linked=1
link_one "$ROOT/taha2dev" /usr/local/bin/taha2dev && linked=1
link_one "$ROOT/taha2dev" "$HOME/bin/taha2dev" && linked=1

if [ "$linked" -eq 0 ]; then
  echo "Could not create a symlink. Run from this folder:"
  echo "  $ROOT/airdroplab start"
  echo "  $ROOT/taha2dev start"
fi

mkdir -p "$HOME/.airdroplab/logs" "$HOME/.airdroplab/history"
mkdir -p "$HOME/.taha2dev/logs"
echo "Data directory: $HOME/.airdroplab"
echo "Data directory: $HOME/.taha2dev"

echo
echo "Installed. Try:"
echo "  airdroplab start"
echo "  taha2dev start"
echo "  taha2dev assess --ap lab-guest --yes"
echo
echo "Both tools are LOCAL SIMULATIONS."
echo "taha2dev never cracks Wi-Fi, captures handshakes, or kicks real users."
