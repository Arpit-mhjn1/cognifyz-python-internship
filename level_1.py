"""Cognifyz Python Development Internship — Level 1 (Tasks 1 to 5).

Tasks included:
1. String Reversal
2. Temperature Conversion (Celsius <-> Fahrenheit)
3. Email Validator
4. Basic Calculator (+, -, *, /, %)
5. Palindrome Checker
"""

from __future__ import annotations

import argparse
import math
import re
from typing import Any, Callable

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

_LOCAL_PART_RE = re.compile(r"^[A-Za-z0-9._+-]+$")
_DOMAIN_LABEL_RE = re.compile(r"^[A-Za-z0-9-]+$")
_OPERATIONS: dict[str, Callable[[float, float], float]] = {
    "+": lambda x, y: x + y,
    "-": lambda x, y: x - y,
    "*": lambda x, y: x * y,
    "/": lambda x, y: x / y,
    "%": lambda x, y: x % y,
}


def _validate_real_number(value: Any, name: str = "value") -> float:
    """Validate that value is a finite real int/float and not a bool."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be a finite number.")
    return num


def reverse_string(text: str) -> str:
    """Return the reverse of the input string."""
    if not isinstance(text, str):
        raise TypeError("text must be a string.")
    return text[::-1]


def convert_temperature(value: float, unit: str) -> tuple[float, str]:
    """Convert temperature between Celsius and Fahrenheit.

    Returns a (converted_value, target_unit_symbol) tuple.
    """
    temp = _validate_real_number(value, "temperature")
    if not isinstance(unit, str):
        raise TypeError("unit must be a string ('C' or 'F').")

    normalized = unit.strip().lower().lstrip("°")
    if normalized in {"c", "celsius"}:
        if temp < -273.15:
            raise ValueError("Celsius temperature cannot be below absolute zero (-273.15°C).")
        return ((temp * 9.0 / 5.0) + 32.0, "F")
    if normalized in {"f", "fahrenheit"}:
        if temp < -459.67:
            raise ValueError("Fahrenheit temperature cannot be below absolute zero (-459.67°F).")
        return ((temp - 32.0) * 5.0 / 9.0, "C")
    raise ValueError("Unsupported unit. Enter 'C' for Celsius or 'F' for Fahrenheit.")


def validate_email_with_reason(email: str) -> tuple[bool, str]:
    """Validate email syntax and return (is_valid, explanation)."""
    if not isinstance(email, str) or not email:
        return (False, "Email must be a non-empty string.")
    if any(ch.isspace() for ch in email):
        return (False, "Email must not contain whitespace.")
    if len(email) > 254:
        return (False, "Email exceeds the 254-character limit.")
    if email.count("@") != 1:
        return (False, "Email must contain exactly one '@' symbol.")

    local, domain = email.split("@")
    if not (1 <= len(local) <= 64):
        return (False, "Local part must be between 1 and 64 characters.")
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return (False, "Local part cannot start/end with '.' or contain '..'.")
    if not _LOCAL_PART_RE.match(local):
        return (False, "Local part contains invalid characters.")

    if not (1 <= len(domain) <= 253) or "." not in domain:
        return (False, "Domain must include a dot and be at most 253 characters.")

    labels = domain.split(".")
    for label in labels:
        if not (1 <= len(label) <= 63):
            return (False, "Domain labels must be 1 to 63 characters (no empty labels).")
        if label.startswith("-") or label.endswith("-"):
            return (False, "Domain labels cannot start or end with a hyphen.")
        if not _DOMAIN_LABEL_RE.match(label):
            return (False, "Domain labels may only contain letters, digits, and hyphens.")

    tld = labels[-1]
    if len(tld) < 2 or not (tld.isalpha() or tld.lower().startswith("xn--")):
        return (False, "Top-level domain must be at least 2 letters.")

    return (True, "Valid email address.")


def is_valid_email(email: str) -> bool:
    """Return True if email passes structural format validation."""
    valid, _ = validate_email_with_reason(email)
    return valid


def calculate(a: float, b: float, operator: str) -> float:
    """Evaluate basic arithmetic (+, -, *, /, %) on two finite real numbers."""
    left = _validate_real_number(a, "first number")
    right = _validate_real_number(b, "second number")
    if not isinstance(operator, str):
        raise TypeError("operator must be a string.")

    op = operator.strip()
    if op not in _OPERATIONS:
        raise ValueError("Unsupported operator. Choose one of: +, -, *, /, %.")
    if op in {"/", "%"} and right == 0.0:
        raise ZeroDivisionError("Cannot divide or take modulo by zero.")
    return _OPERATIONS[op](left, right)


def is_palindrome(text: str) -> bool:
    """Check whether a word, phrase, or sequence reads the same backward as forward.

    Ignores case and non-alphanumeric punctuation/spaces; returns False if no
    alphanumeric characters are present.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string.")
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    if not cleaned:
        return False
    return cleaned == cleaned[::-1]


def run_task_1(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Task 1: String Reversal."""
    text = input_fn("Enter a string to reverse: ")
    output_fn(f"Reversed string: {reverse_string(text)}")


def run_task_2(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Task 2: Temperature Conversion."""
    raw_value = input_fn("Enter temperature value: ").strip()
    raw_unit = input_fn("Enter unit (C for Celsius, F for Fahrenheit): ").strip()
    try:
        value = float(raw_value)
        converted, target_unit = convert_temperature(value, raw_unit)
    except ValueError as exc:
        output_fn(f"Error: {exc}")
        return
    output_fn(f"Converted temperature: {converted:.2f}°{target_unit}")


def run_task_3(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Task 3: Email Validator."""
    email = input_fn("Enter an email address to validate: ")
    valid, reason = validate_email_with_reason(email)
    status = "Valid" if valid else "Invalid"
    output_fn(f"{status}: {reason}")


def run_task_4(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Task 4: Basic Calculator."""
    try:
        first = float(input_fn("Enter first number: ").strip())
        second = float(input_fn("Enter second number: ").strip())
        operator = input_fn("Enter operator (+, -, *, /, %): ").strip()
        result = calculate(first, second, operator)
    except (ValueError, ZeroDivisionError) as exc:
        output_fn(f"Error: {exc}")
        return
    output_fn(f"Result: {first:g} {operator} {second:g} = {result:g}")


def run_task_5(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Task 5: Palindrome Checker."""
    text = input_fn("Enter a word, phrase, or sequence: ")
    if is_palindrome(text):
        output_fn(f'"{text}" is a palindrome.')
    else:
        output_fn(f'"{text}" is not a palindrome.')


_TASK_RUNNERS: dict[int, tuple[str, Callable[[InputFn, OutputFn], None]]] = {
    1: ("String Reversal", run_task_1),
    2: ("Temperature Conversion", run_task_2),
    3: ("Email Validator", run_task_3),
    4: ("Calculator Program", run_task_4),
    5: ("Palindrome Checker", run_task_5),
}


def main(argv: list[str] | None = None) -> int:
    """Run Level 1 tasks via CLI flag or interactive menu."""
    parser = argparse.ArgumentParser(description="Cognifyz Python Internship — Level 1")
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
        print("\n=== Level 1 Menu ===")
        for num, (title, _) in _TASK_RUNNERS.items():
            print(f"  {num}. {title}")
        print("  0. Exit")
        choice = input("Select a task (0-5): ").strip()
        if choice == "0":
            print("Exiting Level 1.")
            return 0
        if choice.isdigit() and int(choice) in _TASK_RUNNERS:
            title, runner = _TASK_RUNNERS[int(choice)]
            print(f"\n--- {title} ---")
            runner(input, print)
        else:
            print("Invalid choice. Please enter a number from 0 to 5.")


if __name__ == "__main__":
    raise SystemExit(main())
