# Safety policy — Taha2Dev AirDropLab

This software is a **local simulation / authorized test lab**. It is not AirDrop.

## Hard rules (enforced in code)

1. **No AirDrop API use.** The lab never calls Apple sharing, AWDL, or Continuity services.
2. **No permission bypass.** Incoming transfers are a prompt in *this* terminal only.
3. **No auto-accept / auto-reject on another device.** Decisions happen only where you type A or R.
4. **No nearby-device discovery.** There is no BLE, Bonjour, or Wi‑Fi scan.
5. **No spam or flood.** Attempts run serially with a user-configured delay. There is no parallel blast mode.
6. **No exploits.** The codebase contains no payloads, reverse engineering, or vulnerability use.
7. **Local environment only.** State is stored under `~/.airdroplab/`. Test files are read from disk you already control.
8. **Labeled simulation.** Every screen says `SIMULATION / AUTHORIZED LAB`.

## Authorized use

Use this tool only when:

- You own the iPhone running iSH, **or**
- You have **explicit authorization** to run a local rehearsal on that device.

“Authorized devices” in the UI are **named local profiles**, not discovered phones.

## Start gate

A test cannot start until you type `AUTHORIZED` after reading the disclaimer. That acknowledgement is logged locally. It does not grant network powers the program does not have.

## What “Failed” means

`Failed` is for **local** errors only (missing file, invalid settings, interrupted I/O). It is not a remote exploit result.

## Reporting misuse

If someone asks you to turn this lab into a real AirDrop spammer, scanner, or bypass: **do not**. That would violate Apple’s security model and this project’s purpose.

---

# Taha2Dev WiFiLab

Same policy for the `taha2dev` Wi-Fi **test tool**:

- No password cracking
- No handshake or packet capture from the air
- No deauthentication / kicking real clients
- No WPS attacks
- No rogue AP
- No neighbor AP scanning

`taha2dev users` shows **lab fixtures**. Removing a lab client only edits local JSON.
