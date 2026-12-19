"""Tests for Level 1 Cognifyz Python Development tasks."""

import pytest

import level_1


def test_reverse_string_and_type_error():
    assert level_1.reverse_string("hello") == "olleh"
    assert level_1.reverse_string("") == ""
    assert level_1.reverse_string("A man 123") == "321 nam A"
    with pytest.raises(TypeError):
        level_1.reverse_string(123)  # type: ignore[arg-type]


def test_convert_temperature_valid_and_invalid():
    val, unit = level_1.convert_temperature(0, "C")
    assert val == pytest.approx(32.0)
    assert unit == "F"

    val, unit = level_1.convert_temperature(212, "fahrenheit")
    assert val == pytest.approx(100.0)
    assert unit == "C"

    val, unit = level_1.convert_temperature(-40, "°c")
    assert val == pytest.approx(-40.0)
    assert unit == "F"

    with pytest.raises(ValueError):
        level_1.convert_temperature(-300, "C")
    with pytest.raises(ValueError):
        level_1.convert_temperature(-500, "F")
    with pytest.raises(ValueError):
        level_1.convert_temperature(25, "K")
    with pytest.raises((TypeError, ValueError)):
        level_1.convert_temperature(True, "C")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        level_1.convert_temperature(float("nan"), "C")
    with pytest.raises(ValueError):
        level_1.convert_temperature(float("inf"), "F")


def test_email_validator_rules():
    assert level_1.is_valid_email("user.name+tag@example.co.in") is True
    assert level_1.is_valid_email("intern_2026@cognifyz-tech.com") is True

    invalid_cases = [
        "",
        "plainaddress",
        " user@example.com",
        "user@example.com ",
        "a@b@c.com",
        ".user@example.com",
        "user.@example.com",
        "user..name@example.com",
        "user@sub..example.com",
        "user@-example.com",
        "user@example-.com",
        "user@localhost",
        "user@domain.c",
        "user@domain.123",
        ("a" * 65) + "@example.com",
        ("a" * 60) + "@" + ("b." * 100) + "com",
    ]
    for candidate in invalid_cases:
        assert level_1.is_valid_email(candidate) is False, f"Expected invalid: {candidate!r}"

    assert level_1.is_valid_email(None) is False  # type: ignore[arg-type]


def test_calculator_operations_and_guards():
    assert level_1.calculate(10, 5, "+") == 15
    assert level_1.calculate(10, 5, "-") == 5
    assert level_1.calculate(10, 5, "*") == 50
    assert level_1.calculate(10, 4, "/") == pytest.approx(2.5)
    assert level_1.calculate(10, 3, "%") == 1

    with pytest.raises(ZeroDivisionError):
        level_1.calculate(10, 0, "/")
    with pytest.raises(ZeroDivisionError):
        level_1.calculate(10, 0, "%")
    with pytest.raises(ValueError):
        level_1.calculate(10, 2, "^")
    with pytest.raises((TypeError, ValueError)):
        level_1.calculate(True, 2, "+")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        level_1.calculate(float("inf"), 2, "+")


def test_palindrome_checker():
    assert level_1.is_palindrome("madam") is True
    assert level_1.is_palindrome("racecar") is True
    assert level_1.is_palindrome("A man, a plan, a canal: Panama") is True
    assert level_1.is_palindrome("12321") is True
    assert level_1.is_palindrome("python") is False
    assert level_1.is_palindrome("") is False
    assert level_1.is_palindrome("...!!!") is False
    with pytest.raises(TypeError):
        level_1.is_palindrome(12321)  # type: ignore[arg-type]


def test_level_1_interactive_runners_and_cli():
    outputs: list[str] = []
    inputs = iter(["hello"])
    level_1.run_task_1(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("olleh" in line for line in outputs)

    outputs.clear()
    inputs = iter(["100", "C"])
    level_1.run_task_2(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("212.00" in line for line in outputs)

    outputs.clear()
    inputs = iter(["intern@cognifyz.com"])
    level_1.run_task_3(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("valid" in line.lower() for line in outputs)

    outputs.clear()
    inputs = iter(["10", "0", "/"])
    level_1.run_task_4(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("zero" in line.lower() for line in outputs)

    outputs.clear()
    inputs = iter(["racecar"])
    level_1.run_task_5(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("palindrome" in line.lower() for line in outputs)

    assert level_1.main(["--task", "0"]) == 0
