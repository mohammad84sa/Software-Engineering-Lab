"""Password requirement checking and cryptographically random suggestions."""
from __future__ import annotations

import secrets
import string
from dataclasses import dataclass

MIN_LENGTH = 8
DEFAULT_LENGTH = 16
GROUPS = (string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation)
ALPHABET = "".join(GROUPS)
RULES = (
    ("lower", "At least one lowercase English letter (a–z)"),
    ("upper", "At least one uppercase English letter (A–Z)"),
    ("digit", "At least one English digit (0–9)"),
    ("special", "At least one ASCII special character (! @ # $ %)"),
    ("length", f"At least {MIN_LENGTH} characters"),
)


@dataclass(frozen=True)
class Assessment:
    checks: dict[str, bool]

    @property
    def meets_requirements(self) -> bool:
        return all(self.checks.values())

    @property
    def passed(self) -> int:
        return sum(self.checks.values())

    @property
    def missing(self) -> list[str]:
        return [label for key, label in RULES if not self.checks[key]]


def assess(password: str) -> Assessment:
    """Check the assignment's five exact conditions; never save the password."""
    return Assessment({
        "lower": any(char in string.ascii_lowercase for char in password),
        "upper": any(char in string.ascii_uppercase for char in password),
        "digit": any(char in string.digits for char in password),
        "special": any(char in string.punctuation for char in password),
        "length": len(password) >= MIN_LENGTH,
    })


def generate_password(length: int = DEFAULT_LENGTH) -> str:
    """Guarantee every character class and shuffle using system randomness."""
    if not isinstance(length, int) or isinstance(length, bool) or length < MIN_LENGTH:
        raise ValueError(f"Password length must be an integer of at least {MIN_LENGTH}.")
    chars = [secrets.choice(group) for group in GROUPS]
    chars.extend(secrets.choice(ALPHABET) for _ in range(length - len(chars)))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)
