import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="csv", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.csv").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_syntax(self):
        self.run_file("email\na..b@example.org\nq@-bad.com", 2)

    def test_duplicate(self):
        self.run_file("email\na@example.org\nA@example.org", 1)

    def test_role(self):
        self.run_file("email\ninfo@example.org", 1)

    def test_typo(self):
        self.run_file("email\nabc@gmial.com", 1)

    def test_temporary(self):
        self.run_file("email\nx@mailinator.com", 1)

    def test_quoted(self):
        self.run_file('email\n"""a b""@example.com"', 0)
