# Taha2Dev WiFiLab — test tool

**Local Wi-Fi rehearsal for iPhone (iSH), Android (Termux), and Windows.**

This is a **test lab**, not a pentest radio. It does not scan neighbors, capture handshakes, crack passwords, send deauth, run WPS attacks, or kick real users.

```
Taha2Dev WiFiLab
--------------------
SIMULATION / AUTHORIZED WIFI TEST LAB
LOCAL SIMULATION ONLY
Radio / monitor / inject / deauth: disabled
```

## What you can do

| Command | Behavior |
| --- | --- |
| `taha2dev start` | Dark dashboard |
| `taha2dev users` | Show **simulated** lab clients |
| `taha2dev assess --ap lab-guest --yes` | Hardening checklist vs a lab profile |
| `taha2dev monitor --ticks 8 --delay 1 --yes` | Fake IDS-style event stream |
| `taha2dev status` / `stop` | Session control |
| `taha2dev blocked` | Modules that will never ship |

Lab APs (fixtures, not discovered):

- `lab-home` — Taha2Dev-Lab (WPA3, healthy)
- `lab-guest` — Taha2Dev-Guest (WPA2 + WPS flag)
- `lab-iot` — Taha2Dev-IoT (open, intentionally weak)

**Show users** lists those fixtures. **Remove lab client** only flips a JSON flag. It does **not** deauthenticate anyone on a real network.

## Install

**iPhone / iSH**

```sh
apk add python3
cd /path/to/phone-air-droop
chmod +x install.sh taha2dev
./install.sh
taha2dev start
```

**Android / Termux**

```sh
pkg install python
cd /path/to/phone-air-droop
chmod +x taha2dev
./taha2dev start
```

**Windows**

```bat
taha2dev.cmd start
```

Python 3.8+, standard library only.

## Intentionally blocked

Password cracking, handshake capture, packet injection, deauth, kicking live clients, WPS PIN attacks, rogue AP, and neighbor scanning are **not implemented** and must not be added.
