"""Pure logic for a three-level number guessing game."""
from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Difficulty:
    name: str
    upper: int
    attempts: int


LEVELS = {
    "easy": Difficulty("Easy", 20, 7),
    "medium": Difficulty("Medium", 50, 6),
    "hard": Difficulty("Hard", 100, 5),
}


@dataclass(frozen=True)
class Guess:
    value: int
    outcome: str  # low, high, correct
    attempt: int
    remaining: int


class GuessingGame:
    def __init__(self, level: Difficulty, *, rng: random.Random | None = None,
                 target: int | None = None):
        self.level = level
        self._target = (rng or random.Random()).randint(1, level.upper) if target is None else target
        if not 1 <= self._target <= level.upper:
            raise ValueError("Target outside selected range.")
        self.history: list[Guess] = []
        self.state = "playing"

    @property
    def remaining(self) -> int:
        return self.level.attempts - len(self.history)

    @property
    def target(self) -> int:
        if self.state == "playing":
            raise RuntimeError("The target is revealed only after the game ends.")
        return self._target

    def guess(self, value: int) -> Guess:
        if self.state != "playing":
            raise RuntimeError("The game has ended. Start a new game.")
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= self.level.upper:
            raise ValueError(f"Enter a whole number between 1 and {self.level.upper}.")
        if value == self._target:
            outcome = "correct"
        elif value < self._target:
            outcome = "low"
        else:
            outcome = "high"
        result = Guess(value, outcome, len(self.history)+1, self.remaining-1)
        self.history.append(result)
        if outcome == "correct":
            self.state = "won"
        elif self.remaining == 0:
            self.state = "lost"
        return result
