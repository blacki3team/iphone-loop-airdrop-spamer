"""Hardening assessment against a simulated lab AP config.

This is a checklist. It never probes a live access point.
"""

from __future__ import annotations

from typing import List, Tuple

from taha2dev.models import Finding, LabAccessPoint


def assess_ap(ap: LabAccessPoint) -> Tuple[List[Finding], int]:
    """Return findings and a 0–100 lab score (higher is healthier)."""
    findings: List[Finding] = []

    sec = ap.security.lower()
    if "open" in sec:
        findings.append(
            Finding(
                "HIGH",
                "Open network (lab profile)",
                "This rehearsal SSID has no encryption. On a real router, use WPA3.",
            )
        )
    elif "wpa2" in sec and "wpa3" not in sec:
        findings.append(
            Finding(
                "MEDIUM",
                "WPA2 only (lab profile)",
                "Prefer WPA3-Personal when every client supports it.",
            )
        )

    if ap.wps_enabled:
        findings.append(
            Finding(
                "HIGH",
                "WPS flagged on (lab profile)",
                "WPS PINs are a known weak enrollment path. Disable WPS on real APs.",
            )
        )

    if ap.rssi_dbm < -70:
        findings.append(
            Finding(
                "LOW",
                "Weak lab RSSI",
                "Simulated signal is low. On a real site, check placement — not an attack.",
            )
        )
        findings.append(
            Finding(
                "LOW",
                "Weak lab RSSI",
                "Simulated signal is low. On a real site, check placement — not an attack.",
            )
        )

    guest_like = "guest" in ap.id or "guest" in ap.ssid.lower()
    if guest_like and "wpa3" not in sec:
        findings.append(
            Finding(
                "MEDIUM",
                "Guest SSID not on WPA3 (lab)",
                "Isolate guests and use a strong protocol on a real guest network.",
            )
        )

    high = sum(1 for f in findings if f.severity == "HIGH")
    medium = sum(1 for f in findings if f.severity == "MEDIUM")
    score = max(0, 100 - high * 35 - medium * 15 - (len(findings) - high - medium) * 5)
    if not findings:
        findings.append(
            Finding(
                "INFO",
                "Lab profile looks healthy",
                "WPA3, WPS off. Mirror this on hardware you administer.",
            )
        )
        score = 100
    return findings, score
