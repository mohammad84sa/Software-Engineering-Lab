"""Start an exercise from the repository root without changing directories."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROJECTS = (
    "array_processor_pro", "network_packet_monitor", "SNAKE_Python_exercise_03",
    "password_lab", "number_guessing", "parking_lab",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", nargs="?", type=int, choices=range(1, 7))
    parser.add_argument("--gui", action="store_true", help="Open the desktop version")
    parser.add_argument("--demo", action="store_true", help="Offline terminal demo for exercise 2")
    args = parser.parse_args()
    number = args.number
    if number is None:
        for i, folder in enumerate(PROJECTS, 1):
            print(f"{i}. {folder}")
        choice = input("Choose 1-6 or Q to quit: ").strip().lower()
        if choice == "q":
            return 0
        if choice not in ("1", "2", "3", "4", "5", "6"):
            parser.error("Choose a number from 1 to 6.")
        number = int(choice)
    if args.demo and (number != 2 or args.gui):
        parser.error("Use --demo with exercise 2 in terminal mode.")
    script = "app.py" if args.gui else "main.py"
    if number == 3:
        script = "snake.py"
    command = [sys.executable, script]
    if args.demo:
        command.append("--demo")
    return subprocess.call(command, cwd=ROOT / PROJECTS[number - 1])


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nClosed.")
