"""Terminal interface. The input password is not echoed or logged."""
from __future__ import annotations

import argparse
from getpass import getpass

from passwords import DEFAULT_LENGTH, MIN_LENGTH, RULES, assess, generate_password


def main():
    parser = argparse.ArgumentParser(description="DEV LAB | Password checker and generator")
    parser.add_argument("--generate", action="store_true", help="Generate a password without checking input")
    parser.add_argument("--length", type=int, default=DEFAULT_LENGTH, help="Suggested password length (default 16)")
    args = parser.parse_args()
    if not MIN_LENGTH <= args.length <= 256:
        parser.error("--length must be between 8 and 256")
    print("DEV LAB / EXERCISE 04 / PASSWORD LAB")
    print("Checks assignment rules only; meeting them does not guarantee account security.")
    if args.generate:
        print("Suggested password:", generate_password(args.length))
        return 0
    while True:
        try:
            password = getpass("\nEnter a password (hidden): ")
        except (KeyboardInterrupt, EOFError):
            return 0
        result = assess(password)
        del password
        print("\nRequirements:")
        for key, label in RULES:
            print(f"  [{'PASS' if result.checks[key] else 'FAIL'}] {label}")
        print(f"\n{result.passed}/5 conditions satisfied.")
        if result.meets_requirements:
            print("Strong according to the exercise's five rules.")
        else:
            print("Weak password. Missing requirements:")
            for label in result.missing:
                print("  -", label)
            print("Suggested password:", generate_password(args.length))
        try:
            choice = input("\nCheck another password? [y/N]: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            return 0
        if choice not in ("y", "yes"):
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
