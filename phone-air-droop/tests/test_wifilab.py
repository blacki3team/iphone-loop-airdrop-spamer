"""Taha2Dev WiFiLab tests — simulation only."""

from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="taha2dev-test-")
os.environ["TAHA2DEV_HOME"] = _TMP

from taha2dev.catalog import default_lab_aps
from taha2dev.cli import main
from taha2dev.engine import MonitorEngine
from taha2dev.hardening import assess_ap
from taha2dev.safety import REQUIRED_ACK, confirm_authorized
from taha2dev.ui.dashboard import render_cli_status
from taha2dev.models import SessionState


class HardeningTests(unittest.TestCase):
    def test_home_is_healthy(self):
        home = default_lab_aps()[0]
        findings, score = assess_ap(home)
        self.assertEqual(home.ssid, "Taha2Dev-Lab")
        self.assertFalse(home.wps_enabled)
        self.assertEqual(score, 100)
        self.assertTrue(any(f.severity == "INFO" for f in findings))

    def test_guest_flags_wps_and_wpa2(self):
        guest = default_lab_aps()[1]
        findings, score = assess_ap(guest)
        titles = [f.title for f in findings]
        self.assertTrue(any("WPS" in t for t in titles))
        self.assertTrue(any("WPA2" in t for t in titles))
        self.assertLess(score, 100)
        self.assertGreaterEqual(sum(1 for f in findings if f.severity == "HIGH"), 1)

    def test_open_iot_is_high(self):
        iot = default_lab_aps()[2]
        findings, score = assess_ap(iot)
        self.assertTrue(any(f.severity == "HIGH" and "Open" in f.title for f in findings))
        self.assertLess(score, 70)


class EngineTests(unittest.TestCase):
    def test_monitor_completes_without_radio(self):
        ap = default_lab_aps()[0]
        engine = MonitorEngine(
            ap=ap,
            ticks=4,
            delay_sec=1,
            sleep_fn=lambda _s: None,
            should_stop=lambda: False,
        )
        state = engine.run()
        self.assertEqual(state.status, "COMPLETE")
        self.assertGreaterEqual(state.stats.events, 4)
        self.assertTrue(any("no packets captured" in e.lower() or "simulation" in e.lower() for e in state.events))
        self.assertTrue(any("not implemented" in e.lower() or "deauth" in e.lower() for e in state.events))


class CliTests(unittest.TestCase):
    def test_help_and_blocked(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            self.assertEqual(main(["help"]), 0)
        self.assertIn("simulation", buf.getvalue().lower())
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            self.assertEqual(main(["blocked"]), 0)
        out = buf.getvalue().lower()
        self.assertIn("cracking", out)
        self.assertIn("deauth", out)

    def test_users_and_status(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            self.assertEqual(main(["users"]), 0)
        self.assertIn("Lab iPhone", buf.getvalue())
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            self.assertEqual(main(["status"]), 0)
        self.assertIn("Taha2Dev WiFiLab", buf.getvalue())

    def test_assess_yes(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["assess", "--ap", "lab-guest", "--yes"])
        self.assertEqual(code, 0)
        self.assertIn("WPS", buf.getvalue())

    def test_status_shape(self):
        state = SessionState(
            session_id="x",
            ap_id="lab-home",
            ap_ssid="Taha2Dev-Lab",
            status="MONITORING",
            last_message="",
        )
        text = render_cli_status(state)
        self.assertIn("Wi-Fi simulation", text)
        self.assertIn("Status: MONITORING", text)

    def test_auth_gate(self):
        self.assertTrue(confirm_authorized(lambda _p: REQUIRED_ACK, writer=lambda _m: None))
        self.assertFalse(confirm_authorized(lambda _p: "hack", writer=lambda _m: None))


if __name__ == "__main__":
    unittest.main()
