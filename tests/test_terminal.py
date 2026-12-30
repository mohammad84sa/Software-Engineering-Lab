"""End-to-end checks with simulated input and isolated data."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run_lab(*args, data=""):
    result = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT,
                            input=data, capture_output=True, encoding="utf-8",
                            timeout=15, env={**os.environ, "PYTHONUTF8": "1"})
    if result.returncode:
        raise AssertionError(result.stderr)
    return result.stdout


class TerminalTests(unittest.TestCase):
    def test_all_windows(self):
        output = run_lab("array_processor_pro/main.py", "--seed", "42")
        self.assertEqual(output.count("Window "), 98)
        self.assertIn("(82 + 15 + 4) / 3 = 33.67", output)

    def test_offline_demo(self):
        output = run_lab("lab.py", "2", "--demo")
        self.assertIn("100/100", output)
        self.assertIn("TCP: 55", output)

    def test_password_suggestion(self):
        output = run_lab("password_lab/main.py", "--generate", "--length", "12")
        value = output.split("Suggested password: ")[-1].strip()
        self.assertEqual(len(value), 12)
        for group in ("[a-z]", "[A-Z]", "[0-9]", "[^a-zA-Z0-9]"):
            self.assertRegex(value, group)

    def test_invalid_guess_then_restart(self):
        # Fix the target only in this test so every run exercises a loss.
        script = ("import sys, random, runpy; sys.path.insert(0, 'number_guessing'); "
                  "random.Random.randint = lambda self, a, b: b; "
                  "runpy.run_path('number_guessing/main.py', run_name='__main__')")
        output = run_lab("-c", script, data="3\n0\n" + "1\n" * 5 + "y\nq\n")
        self.assertIn("Game over!", output)
        self.assertIn("No attempt was used", output)
        self.assertIn("Play again?", output)
        self.assertEqual(output.count("Difficulty:"), 2)

    def test_checkout_across_midnight(self):
        output = run_lab("parking_lab/main.py", "--memory",
                         data="1\nA12\n2026-03-01 19:00\n2\nA12\n2026-03-02 04:00\n3\n0\n")
        self.assertIn("88.00 Toman", output)
        self.assertIn("Active vehicles: 0", output)
