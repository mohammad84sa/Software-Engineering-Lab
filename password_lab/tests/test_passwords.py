import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from passwords import assess, generate_password
import main


class PasswordTests(unittest.TestCase):
    def test_all_requirements_met(self):
        self.assertTrue(assess("Abcdef1!").meets_requirements)

    def test_no_lowercase(self):
        self.assertFalse(assess("ABCDEF1!").checks["lower"])

    def test_no_uppercase(self):
        self.assertFalse(assess("abcdef1!").checks["upper"])

    def test_no_digit(self):
        self.assertFalse(assess("Abcdefg!").checks["digit"])

    def test_no_special(self):
        self.assertFalse(assess("Abcdefg1").checks["special"])

    def test_short_password(self):
        result = assess("Ab1!")
        self.assertEqual(result.passed, 4)
        self.assertFalse(result.checks["length"])

    def test_english_letters_and_ascii_digits_only(self):
        result = assess("Ää۱۲۳۴۵!")
        self.assertFalse(result.checks["lower"])
        self.assertFalse(result.checks["upper"])
        self.assertFalse(result.checks["digit"])

    def test_space_is_not_special(self):
        self.assertFalse(assess("Abcdef1 ").checks["special"])

    def test_generator_meets_rules_at_various_lengths(self):
        for length in (8, 16, 32, 64):
            for _ in range(20):
                value = generate_password(length)
                self.assertEqual(len(value), length)
                self.assertTrue(assess(value).meets_requirements)

    def test_generator_rejects_bad_lengths(self):
        for value in (0, 7, 8.5, True):
            with self.assertRaises(ValueError):
                generate_password(value)

    def test_cli_weak_password_reports_missing_rules_and_suggests(self):
        output = io.StringIO()
        with patch("sys.argv", ["main.py"]), patch.object(main, "getpass", return_value="abc"), \
                patch("builtins.input", return_value="n"), redirect_stdout(output):
            self.assertEqual(main.main(), 0)
        text = output.getvalue()
        self.assertIn("Weak password", text)
        self.assertIn("[FAIL]", text)
        generated = text.split("Suggested password: ")[1].splitlines()[0]
        self.assertTrue(assess(generated).meets_requirements)


if __name__ == "__main__":
    unittest.main()
