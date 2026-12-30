"""Interactive terminal number guessing game."""
from __future__ import annotations

from guessing import LEVELS, GuessingGame


def choose_level():
    print("\nDifficulty:")
    levels = list(LEVELS.values())
    for i, level in enumerate(levels, 1):
        print(f"  {i}. {level.name:6} | 1–{level.upper:<3} | {level.attempts} attempts")
    print("  Q. Quit")
    while True:
        choice = input("Select level: ").strip().lower()
        if choice == "q":
            return None
        if choice in LEVELS:
            return LEVELS[choice]
        if choice in ("1", "2", "3"):
            return levels[int(choice)-1]
        print("Invalid choice. Enter 1, 2, 3 or Q.")


def play(game):
    print(f"\n{game.level.name}: Guess an integer from 1 to {game.level.upper}.")
    while game.state == "playing":
        try:
            value = int(input(f"Guess ({game.remaining} remaining): "))
            result = game.guess(value)
        except ValueError:
            print(f"Please enter a whole number from 1 to {game.level.upper}. No attempt was used.")
            continue
        if result.outcome == "correct":
            print(f"Correct! You won in {result.attempt} attempt(s). Number: {game.target}")
        else:
            hint = "Too low — guess higher." if result.outcome == "low" else "Too high — guess lower."
            print(f"{hint} | {result.remaining} attempt(s) left.")
    if game.state == "lost":
        print(f"Game over! The correct number was {game.target}.")


def main():
    print("DEV LAB / EXERCISE 05 / NUMBER GUESSING")
    try:
        while True:
            level = choose_level()
            if level is None:
                return 0
            play(GuessingGame(level))
            if input("Play again? [Y/n]: ").strip().lower() not in ("", "y", "yes"):
                return 0
    except (KeyboardInterrupt, EOFError):
        print("\nGame closed.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
