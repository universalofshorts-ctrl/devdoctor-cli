import argparse
import io
import json
import os
import socket
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import devdoctor as d


class TestDiagnostics(unittest.TestCase):
    def test_busy_then_released(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            port = listener.getsockname()[1]
            self.assertFalse(d.check_port(port)["ok"])
        self.assertTrue(d.check_port(port)["ok"])

    def test_port_bounds(self):
        for value in ["0", "-1", "65536", "http"]:
            with self.assertRaises(argparse.ArgumentTypeError):
                d.port_number(value)
        self.assertEqual(d.port_number("65535"), 65535)

    def test_invalid_package(self):
        for value in ["../demo", "-e", "demo==2", ""]:
            with self.assertRaises(argparse.ArgumentTypeError):
                d.package_name(value)

    @patch.dict(os.environ, {"PATH": "relative" + os.pathsep})
    def test_path(self):
        self.assertEqual(d.check_path()["detail"], "1 empty, 1 relative entries")

    @patch("devdoctor.shutil.which", return_value=None)
    def test_missing_command(self, which):
        row = d.check_tool("git", "Git")
        self.assertFalse(row["ok"])
        self.assertIn("PATH", row["hint"])

    @patch("devdoctor.shutil.which", return_value=sys.executable)
    @patch("devdoctor.subprocess.run")
    def test_version(self, run, which):
        run.return_value = subprocess.CompletedProcess([], 0, "git version 2.43.1.windows.1")
        self.assertEqual(d.check_tool("git", "Git")["detail"], "2.43.1")

    @patch("devdoctor.shutil.which", return_value=sys.executable)
    @patch("devdoctor.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 5))
    def test_timeout(self, run, which):
        self.assertEqual(d.check_tool("git", "Git")["detail"], "timed out")

    @patch("devdoctor.metadata.version", return_value="3.2")
    def test_installed(self, version):
        self.assertEqual(d.check_package("example")["detail"], "3.2")

    @patch.dict(os.environ, {"PATH": os.path.dirname(sys.executable)})
    @patch("devdoctor.metadata.version", side_effect=d.metadata.PackageNotFoundError)
    def test_json_failure(self, version):
        output = io.StringIO()
        with redirect_stdout(output):
            code = d.main(["--python-only", "--json", "--package", "demo", "--package", "demo"])
        report = json.loads(output.getvalue())
        self.assertEqual(code, 1)
        self.assertEqual(report["failures"], 1)
        self.assertEqual(len(report["checks"]), 3)
        self.assertNotIn(sys.executable, output.getvalue())

    @patch.dict(os.environ, {"PATH": os.path.dirname(sys.executable)})
    def test_success(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(d.main(["--python-only"]), 0)
        self.assertIn("2/2 checks passed", output.getvalue())


if __name__ == "__main__":
    unittest.main()
