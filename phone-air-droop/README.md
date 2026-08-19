# Taha2Dev labs

Two **local simulation** tools in this folder:

| Tool | Command | Purpose |
| --- | --- | --- |
| AirDropLab | `airdroplab` | AirDrop-style accept/reject rehearsal |
| WiFiLab | `taha2dev` | Wi-Fi hardening / monitor **test lab** (no radio attacks) |

WiFiLab runs on **iPhone (iSH)**, **Android (Termux)**, and **Windows**. See [docs/WIFILAB.md](docs/WIFILAB.md).

---

# Taha2Dev AirDropLab

**Simulation / authorized test lab for iPhone (iSH terminal).**

Taha2Dev AirDropLab is a **local AirDrop-style workflow simulator**. It does **not** talk to Apple AirDrop, does **not** scan nearby devices, and does **not** send files to anyone. Every “incoming transfer” is a prompt on **this** iSH session so you can rehearse accept / reject / timeout handling on devices you own or are explicitly authorized to test.

```
Taha2Dev AirDropLab
--------------------
Mode: LOCAL SIMULATION ONLY
AirDrop / BLE / AWDL: disabled
```

## What this is

- A dark, mobile-first **terminal dashboard** for iSH on iPhone
- A CLI (`airdroplab`) for start / test / status / stop
- A **simulated** permission screen (ACCEPT / REJECT / TIMEOUT)
- Live counters, average response time, history, and an event log

## What this is not

- Not a real AirDrop client
- Not a permission bypass
- Not a nearby-device scanner
- Not a spam / flood tool
- Not an exploit or reverse-engineering kit

See [SAFETY.md](SAFETY.md) before use.

## Requirements (iPhone / iSH)

1. Install **iSH** from the App Store.
2. Open iSH (Alpine Linux shell).
3. Copy this project into iSH (Files app → iSH, or `wget`/`git` if available).
4. Run the installer:

```sh
cd /path/to/phone-air-droop
chmod +x install.sh airdroplab
./install.sh
```

The installer installs **Python 3** via `apk` if needed and links the `airdroplab` command. There are **no pip dependencies** — the lab uses the Python standard library only (iSH-friendly).

## Quick start

```sh
airdroplab start
```

Or run a configured simulation immediately:

```sh
airdroplab test --attempts 10 --delay 5 --timeout 30
```

Other commands:

```sh
airdroplab status
airdroplab stop
airdroplab devices
airdroplab history
airdroplab help
```

### Typical test (from the dashboard)

1. Select a **test session** (local authorized profile).
2. Select a **test file** from `samples/` or type a path you own.
3. Set attempts, delay, and timeout (example: `10` / `5s` / `30s`).
4. Confirm the safety dialog (`AUTHORIZED`).
5. For each attempt the lab shows `Sending...` then `Waiting for response...`
6. A simulated **Incoming Transfer** screen appears. Type:

   - `A` + Enter → **ACCEPT**
   - `R` + Enter → **REJECT**
   - wait until the timer hits 0 → **TIMEOUT**

7. After the delay, the next attempt starts. Use `P` to pause, `X` to stop.

### Example CLI output

```
Taha2Dev AirDropLab
--------------------
Test: AirDrop Simulation
Attempts: 10
Current: 3/10
Accepted: 1
Rejected: 1
Timeout: 0
Status: WAITING
```

## Layout (iPhone terminal)

The dashboard is designed for a **narrow iSH screen**:

- Session / file / attempts / delay / timeout
- Large Start / Pause / Stop actions
- Live progress bar
- Success / Rejected / Timeout / Failed counters
- Transfer history
- Event console

## Project layout

```
airdroplab                 POSIX launcher (ash / sh)
install.sh                 iSH installer (apk add python3)
src/airdroplab/            Python package (stdlib only)
samples/                   Harmless local test files
docs/                      Extra iSH notes
tests/                     unittest suite
```

## Architecture

| Module | Role |
| --- | --- |
| `cli.py` | Command parsing and entry |
| `engine.py` | Attempt loop, delay, timeout, pause/stop |
| `models.py` | Sessions, attempts, history records |
| `safety.py` | Simulation banners and start confirmation |
| `storage.py` | Local JSON state under `~/.airdroplab/` |
| `ui/` | ANSI dashboard, incoming-transfer prompt, menus |

The engine never opens sockets, never scans BLE/Wi‑Fi, and never calls AirDrop APIs. Results are written only to local JSON and the on-screen log.

## Uninstall

```sh
rm -f /usr/local/bin/airdroplab
rm -rf ~/.airdroplab
```

Then delete the project folder if you no longer need it.

## License

Use only on devices you own or have written authorization to test. See [SAFETY.md](SAFETY.md).
