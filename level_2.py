"""Cognifyz Python Development Internship — Level 2 (Tasks 1 to 5).

Tasks included:
1. Guessing Game (1 to 100)
2. Number Guesser (custom range)
3. Password Strength Checker
4. Fibonacci Sequence Generator
5. File Manipulation (alphabetical word frequency counter)
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import random
import re
import string
from typing import Any, Callable

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

DEFAULT_SAMPLE_TEXT = Path(__file__).resolve().parent / "sample_data" / "sample_text.txt"
_WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")


def _prompt_int(prompt: str, input_fn: InputFn, output_fn: OutputFn) -> int:
    """Prompt repeatedly until the user provides a valid integer."""
    while True:
        raw = input_fn(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            output_fn("Please enter a valid whole number.")


def play_guessing_round(
    low: int,
    high: int,
    target: int | None = None,
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> int:
    """Run one number-guessing session within [low, high] and return attempts taken."""
    if low >= high:
        raise ValueError("Lower bound must be strictly less than upper bound.")

    secret = random.randint(low, high) if target is None else target
    if not (low <= secret <= high):
        raise ValueError(f"target must fall within [{low}, {high}].")

    attempts = 0
    while True:
        raw = input_fn(f"Guess a number between {low} and {high}: ").strip()
        try:
            guess = int(raw)
        except ValueError:
            output_fn("Invalid input. Please enter a whole number.")
            continue

        if guess < low or guess > high:
            output_fn(f"Out of range! Enter a number from {low} to {high}.")
            continue

        attempts += 1
        if guess < secret:
            output_fn("Too low! Try again.")
        elif guess > secret:
            output_fn("Too high! Try again.")
        else:
            output_fn(f"Correct! You guessed {secret} in {attempts} attempt(s).")
            return attempts


def run_guessing_game(
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
    target: int | None = None,
) -> int:
    """Task 1: Guessing game for a random number between 1 and 100."""
    output_fn("I'm thinking of a number between 1 and 100.")
    return play_guessing_round(1, 100, target=target, input_fn=input_fn, output_fn=output_fn)


def run_number_guesser(
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
    target: int | None = None,
) -> int:
    """Task 2: Guessing game over a user-specified [low, high] range."""
    while True:
        low = _prompt_int("Enter the lower bound: ", input_fn, output_fn)
        high = _prompt_int("Enter the upper bound: ", input_fn, output_fn)
        if low < high:
            break
        output_fn("Upper bound must be greater than lower bound. Please try again.")

    output_fn(f"I've picked a number between {low} and {high}.")
    return play_guessing_round(low, high, target=target, input_fn=input_fn, output_fn=output_fn)


def evaluate_password_strength(password: str) -> dict[str, Any]:
    """Evaluate password strength across length, character variety, and whitespace."""
    if not isinstance(password, str):
        raise TypeError("password must be a string.")

    checks = {
        "min_length": len(password) >= 8,
        "bonus_length": len(password) >= 12,
        "has_upper": any(ch.isupper() for ch in password),
        "has_lower": any(ch.islower() for ch in password),
        "has_digit": any(ch.isdigit() for ch in password),
        "has_special": any(ch in string.punctuation for ch in password),
        "no_whitespace": not any(ch.isspace() for ch in password),
    }

    score = sum(
        int(checks[key])
        for key in (
            "min_length",
            "bonus_length",
            "has_upper",
            "has_lower",
            "has_digit",
            "has_special",
        )
    )
    max_score = 6

    suggestions_map = [
        ("min_length", "Use at least 8 characters."),
        ("bonus_length", "Use 12 or more characters for maximum strength."),
        ("has_upper", "Include at least one uppercase letter (A-Z)."),
        ("has_lower", "Include at least one lowercase letter (a-z)."),
        ("has_digit", "Include at least one digit (0-9)."),
        ("has_special", "Include at least one special character (e.g., !@#$%)."),
        ("no_whitespace", "Remove spaces or whitespace characters."),
    ]
    feedback = [msg for key, msg in suggestions_map if not checks[key]]

    if not checks["no_whitespace"]:
        strength = "Weak"
    elif score <= 2:
        strength = "Weak"
    elif score <= 4:
        strength = "Moderate"
    elif score == 5:
        strength = "Strong"
    else:
        strength = "Very Strong"

    return {
        "strength": strength,
        "score": score,
        "max_score": max_score,
        "checks": checks,
        "feedback": feedback,
    }


def run_password_checker(
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> None:
    """Task 3: Interactive runner for Password Strength Checker."""
    password = input_fn("Enter a password to evaluate: ")
    report = evaluate_password_strength(password)
    output_fn(f"Password Strength: {report['strength']} ({report['score']}/{report['max_score']})")
    for item in report["feedback"]:
        output_fn(f"  - {item}")


def generate_fibonacci(terms: int) -> list[int]:
    """Generate the Fibonacci sequence containing `terms` numbers."""
    if isinstance(terms, bool) or not isinstance(terms, int):
        raise TypeError("terms must be an integer.")
    if terms < 0:
        raise ValueError("terms must be a non-negative integer.")

    sequence: list[int] = []
    a, b = 0, 1
    for _ in range(terms):
        sequence.append(a)
        a, b = b, a + b
    return sequence


def run_fibonacci(
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> None:
    """Task 4: Prompt for number of terms and display the Fibonacci sequence."""
    raw = input_fn("Enter number of Fibonacci terms: ").strip()
    try:
        terms = int(raw)
        sequence = generate_fibonacci(terms)
    except ValueError as exc:
        output_fn(f"Error: {exc}")
        return
    if not sequence:
        output_fn("Fibonacci sequence (0 terms): []")
    else:
        output_fn(f"Fibonacci sequence ({terms} terms): {', '.join(str(n) for n in sequence)}")


def count_words_in_file(file_path: str | Path) -> list[tuple[str, int]]:
    """Read a UTF-8 text file and return (word, count) pairs sorted alphabetically."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Text file not found: {path}")

    raw_text = path.read_text(encoding="utf-8")
    normalized = raw_text.replace("\u2019", "'").replace("\u2018", "'").lower()
    tokens = _WORD_RE.findall(normalized)
    counts = Counter(tokens)
    return sorted(counts.items(), key=lambda item: item[0])


def run_file_word_counter(
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> None:
    """Task 5: Read a text file and print alphabetical word frequencies."""
    raw_path = input_fn(
        f"Enter text file path (press Enter for default: {DEFAULT_SAMPLE_TEXT.name}): "
    ).strip()
    target_path = Path(raw_path) if raw_path else DEFAULT_SAMPLE_TEXT
    try:
        counts = count_words_in_file(target_path)
    except (FileNotFoundError, OSError) as exc:
        output_fn(f"Error: {exc}")
        return

    if not counts:
        output_fn(f"No words found in {target_path}.")
        return

    total_words = sum(count for _, count in counts)
    output_fn(f"\nWord Frequencies in {target_path.name} ({len(counts)} unique, {total_words} total):")
    output_fn(f"{'Word':<20} {'Count':>5}")
    output_fn("-" * 26)
    for word, count in counts:
        output_fn(f"{word:<20} {count:>5}")


_TASK_RUNNERS: dict[int, tuple[str, Callable[[InputFn, OutputFn], None]]] = {
    1: ("Guessing Game (1-100)", lambda inp, out: run_guessing_game(inp, out)),
    2: ("Number Guesser (Custom Range)", lambda inp, out: run_number_guesser(inp, out)),
    3: ("Password Strength Checker", run_password_checker),
    4: ("Fibonacci Sequence", run_fibonacci),
    5: ("File Manipulation (Word Count)", run_file_word_counter),
}


def main(argv: list[str] | None = None) -> int:
    """Run Level 2 tasks via CLI flag or interactive menu."""
    parser = argparse.ArgumentParser(description="Cognifyz Python Internship — Level 2")
    parser.add_argument(
        "--task",
        type=int,
        choices=[0, 1, 2, 3, 4, 5],
        help="Run a specific task (1-5) directly, or 0 to exit immediately.",
    )
    args = parser.parse_args(argv)

    if args.task == 0:
        return 0
    if args.task is not None:
        _, runner = _TASK_RUNNERS[args.task]
        runner(input, print)
        return 0

    while True:
        print("\n=== Level 2 Menu ===")
        for num, (title, _) in _TASK_RUNNERS.items():
            print(f"  {num}. {title}")
        print("  0. Exit")
        choice = input("Select a task (0-5): ").strip()
        if choice == "0":
            print("Exiting Level 2.")
            return 0
        if choice.isdigit() and int(choice) in _TASK_RUNNERS:
            title, runner = _TASK_RUNNERS[int(choice)]
            print(f"\n--- {title} ---")
            runner(input, print)
        else:
            print("Invalid choice. Please enter a number from 0 to 5.")


if __name__ == "__main__":
    raise SystemExit(main())
