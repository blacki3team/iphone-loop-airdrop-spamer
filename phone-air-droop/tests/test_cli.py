"""CLI smoke tests (non-interactive)."""

from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="airdroplab-cli-")
os.environ["AIRDROPLAB_HOME"] = _TMP
os.environ["AIRDROPLAB_ROOT"] = str(__import__("pathlib").Path(__file__).resolve().parents[1])

from airdroplab.cli import main


class CliTests(unittest.TestCase):
    def test_help(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["help"])
        self.assertEqual(code, 0)
        out = buf.getvalue()
        self.assertIn("airdroplab", out.lower())
        self.assertIn("simulation", out.lower())

    def test_devices(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["devices"])
        self.assertEqual(code, 0)
        self.assertIn("This iPhone (iSH)", buf.getvalue())
        self.assertIn("not discovered", buf.getvalue().lower())

    def test_status_idle(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["status"])
        self.assertEqual(code, 0)
        self.assertIn("Taha2Dev AirDropLab", buf.getvalue())

    def test_stop(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["stop"])
        self.assertEqual(code, 0)
        self.assertIn("Stop requested", buf.getvalue())

    def test_test_missing_file(self):
        buf = StringIO()
        with mock.patch("sys.stdout", buf):
            code = main(["test", "--file", "/no/such/airdroplab-file", "--yes", "--attempts", "1"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
