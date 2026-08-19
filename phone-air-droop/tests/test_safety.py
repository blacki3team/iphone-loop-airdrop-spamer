"""Safety and stats unit tests."""

from __future__ import annotations

import os
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="airdroplab-safety-")
os.environ["AIRDROPLAB_HOME"] = _TMP

from airdroplab.models import LabStats
from airdroplab.safety import REQUIRED_ACK, SafetyError, assert_local_only, confirm_authorized
from airdroplab.ui.dashboard import render_cli_status
from airdroplab.models import SessionState


class SafetyTests(unittest.TestCase):
    def test_assert_local_only(self):
        assert_local_only(10, 5, 30)
        with self.assertRaises(SafetyError):
            assert_local_only(0, 5, 30)
        with self.assertRaises(SafetyError):
            assert_local_only(10, 0, 30)
        with self.assertRaises(SafetyError):
            assert_local_only(10, 5, 1)

    def test_authorized_gate(self):
        self.assertTrue(confirm_authorized(lambda _p: REQUIRED_ACK, writer=lambda _m: None))
        self.assertFalse(confirm_authorized(lambda _p: "nope", writer=lambda _m: None))
        self.assertFalse(confirm_authorized(lambda _p: "", writer=lambda _m: None))


class StatsTests(unittest.TestCase):
    def test_average_and_completion(self):
        stats = LabStats(total=10, accepted=4, rejected=3, timeout=2, failed=1)
        stats.response_ms_sum = 4000
        stats.response_samples = 4
        self.assertEqual(stats.completion_pct, 100.0)
        self.assertEqual(stats.average_response_ms, 1000.0)
        payload = stats.to_dict()
        self.assertEqual(payload["accepted"], 4)
        self.assertEqual(payload["average_response_ms"], 1000.0)

    def test_cli_status_shape(self):
        state = SessionState(
            session_id="x",
            device_id="local-iphone",
            device_name="This iPhone (iSH)",
            file_path="a",
            file_name="lab-note.txt",
            file_size="1 B",
            attempts=10,
            delay_sec=5,
            timeout_sec=30,
            current=3,
            status="WAITING",
            last_result="",
        )
        state.stats.accepted = 1
        state.stats.rejected = 1
        text = render_cli_status(state)
        self.assertIn("Taha2Dev AirDropLab", text)
        self.assertIn("Attempts: 10", text)
        self.assertIn("Current: 3/10", text)
        self.assertIn("Accepted: 1", text)
        self.assertIn("Rejected: 1", text)
        self.assertIn("Timeout: 0", text)
        self.assertIn("Status: WAITING", text)
        self.assertIn("LOCAL SIMULATION ONLY", text)


class InputWaitTests(unittest.TestCase):
    def test_interpret_keys(self):
        from airdroplab.ui.inputwait import interpret_decision

        self.assertEqual(interpret_decision("a"), "ACCEPTED")
        self.assertEqual(interpret_decision("R"), "REJECTED")
        self.assertEqual(interpret_decision(None), "TIMEOUT")
        self.assertEqual(interpret_decision("x"), "__STOP__")
        self.assertEqual(interpret_decision("p"), "__PAUSE__")
        self.assertIsNone(interpret_decision("zzz"))


if __name__ == "__main__":
    unittest.main()
