"""Exercise 01: generate 100 random integers and calculate 3-item sliding means.

The module is intentionally independent from the GUI so it can also be run
and tested from a terminal.
"""
from __future__ import annotations

import argparse
import random
from collections.abc import Sequence

ARRAY_SIZE = 100
WINDOW_SIZE = 3


def generate_array(
    size: int = ARRAY_SIZE,
    minimum: int = 1,
    maximum: int = 100,
    seed: int | None = None,
) -> list[int]:
    """Return `size` random integers in the inclusive [minimum, maximum] range."""
    if size <= 0:
        raise ValueError("Array size must be positive.")
    if minimum > maximum:
        raise ValueError("Minimum value cannot exceed maximum value.")
    generator = random.Random(seed)
    return [generator.randint(minimum, maximum) for _ in range(size)]


def sliding_averages(numbers: Sequence[int], window: int = WINDOW_SIZE) -> list[float]:
    """Calculate the arithmetic mean for every consecutive, overlapping window."""
    if window <= 0:
        raise ValueError("Window size must be positive.")
    return [
        sum(numbers[start : start + window]) / window
        for start in range(len(numbers) - window + 1)
    ]


def run_cli(seed: int | None = None) -> None:
    """Terminal version required by the assignment."""
    original = generate_array(seed=seed)
    averages = sliding_averages(original)

    print("\n" + "=" * 76)
    print(" ARRAY PROCESSOR | SOFTWARE ENGINEERING LAB | EXERCISE 01")
    print("=" * 76)
    print("\n[1] ORIGINAL ARRAY — 100 RANDOM INTEGERS")
    for start in range(0, len(original), 10):
        row = original[start : start + 10]
        print(f"{start:03d}–{start + len(row) - 1:03d}: " + "  ".join(f"{n:3d}" for n in row))

    print("\n[2] RESULT ARRAY — 98 SLIDING-WINDOW AVERAGES")
    for start in range(0, len(averages), 5):
        row = averages[start : start + 5]
        print(f"{start:03d}–{start + len(row) - 1:03d}: " + "  ".join(f"{n:7.2f}" for n in row))

    print("\n[3] CALCULATION DETAILS")
    for index, average in enumerate(averages):
        group = original[index : index + WINDOW_SIZE]
        print(
            f"Window {index + 1:02d} | indexes {index:02d}, {index+1:02d}, {index+2:02d} "
            f"| ({group[0]} + {group[1]} + {group[2]}) / 3 = {average:.2f}"
        )
    print("\nSummary: input = 100 values | window = 3 | output = 98 averages")
    print("=" * 76)


def main() -> None:
    parser = argparse.ArgumentParser(description="Array Processor — Exercise 01")
    parser.add_argument("--seed", type=int, default=None, help="Optional seed for repeatable output")
    args = parser.parse_args()
    run_cli(args.seed)


if __name__ == "__main__":
    main()
