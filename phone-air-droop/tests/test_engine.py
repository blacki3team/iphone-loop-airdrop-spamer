"""Engine tests — local simulation only."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

# Isolate lab data before importing the package modules that persist JSON.
_TMP = tempfile.mkdtemp(prefix="airdroplab-test-")
os.environ["AIRDROPLAB_HOME"] = _TMP
os.environ["AIRDROPLAB_ROOT"] = str(Path(__file__).resolve().parents[1])

from airdroplab.constants import RESULT_ACCEPTED, RESULT_REJECTED, RESULT_TIMEOUT
from airdroplab.engine import SimulationEngine
from airdroplab.models import DeviceProfile, TestFile
from airdroplab.safety import SafetyError
from airdroplab.storage import load_session


def _device() -> DeviceProfile:
    return DeviceProfile(id="local-iphone", name="This iPhone (iSH)", authorized=True)


def _file() -> TestFile:
    sample = Path(os.environ["AIRDROPLAB_ROOT"]) / "samples" / "lab-note.txt"
    return TestFile(path=str(sample), name=sample.name, size_bytes=sample.stat().st_size, exists=True)


class EngineTests(unittest.TestCase):
    def test_accept_reject_timeout_mix(self):
        sequence = [RESULT_ACCEPTED, RESULT_REJECTED, RESULT_TIMEOUT]
        cursor = {"i": 0}

        def wait(_index, _timeout):
            value = sequence[cursor["i"]]
            cursor["i"] += 1
            return value

        engine = SimulationEngine(
            device=_device(),
            test_file=_file(),
            attempts=3,
            delay_sec=1,
            timeout_sec=5,
            wait_decision=wait,
            sleep_fn=lambda _s: None,
            should_stop=lambda: False,
        )
        state = engine.run()
        self.assertEqual(state.status, "COMPLETE")
        self.assertEqual(state.stats.accepted, 1)
        self.assertEqual(state.stats.rejected, 1)
        self.assertEqual(state.stats.timeout, 1)
        self.assertEqual(state.stats.failed, 0)
        self.assertAlmostEqual(state.stats.completion_pct, 100.0)
        self.assertEqual(len(state.history), 3)
        saved = load_session()
        self.assertIsNotNone(saved)
        self.assertEqual(saved.stats.accepted, 1)

    def test_stop_between_attempts(self):
        flags = {"n": 0}

        def wait(_index, _timeout):
            flags["n"] += 1
            return RESULT_ACCEPTED

        def should_stop():
            return flags["n"] >= 1

        engine = SimulationEngine(
            device=_device(),
            test_file=_file(),
            attempts=5,
            delay_sec=1,
            timeout_sec=5,
            wait_decision=wait,
            sleep_fn=lambda _s: None,
            should_stop=should_stop,
        )
        state = engine.run()
        self.assertEqual(state.status, "STOPPED")
        self.assertEqual(state.stats.accepted, 1)

    def test_missing_file_blocked(self):
        missing = TestFile(path="/no/such/file", name="x", size_bytes=0, exists=False)
        with self.assertRaises(SafetyError):
            SimulationEngine(
                device=_device(),
                test_file=missing,
                attempts=1,
                delay_sec=1,
                timeout_sec=5,
                sleep_fn=lambda _s: None,
            )

    def test_unauthorized_device_blocked(self):
        bad = DeviceProfile(id="x", name="Nope", authorized=False)
        with self.assertRaises(SafetyError):
            SimulationEngine(
                device=bad,
                test_file=_file(),
                attempts=1,
                delay_sec=1,
                timeout_sec=5,
                sleep_fn=lambda _s: None,
            )

    def test_flood_settings_blocked(self):
        with self.assertRaises(SafetyError):
            SimulationEngine(
                device=_device(),
                test_file=_file(),
                attempts=99,
                delay_sec=1,
                timeout_sec=5,
                sleep_fn=lambda _s: None,
            )
        with self.assertRaises(SafetyError):
            SimulationEngine(
                device=_device(),
                test_file=_file(),
                attempts=2,
                delay_sec=0,
                timeout_sec=5,
                sleep_fn=lambda _s: None,
            )


if __name__ == "__main__":
    unittest.main()
