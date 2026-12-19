"""Tests for Level 2 Cognifyz Python Development tasks."""

import pytest

import level_2


def test_guessing_game_1_to_100_hints_and_invalid_input():
    outputs: list[str] = []
    inputs = iter(["abc", "150", "20", "60", "42"])
    attempts = level_2.run_guessing_game(
        input_fn=lambda _: next(inputs),
        output_fn=outputs.append,
        target=42,
    )
    assert attempts == 3
    joined = "\n".join(outputs).lower()
    assert "too low" in joined
    assert "too high" in joined
    assert "correct" in joined or "guessed" in joined


def test_number_guesser_custom_range_validation():
    outputs: list[str] = []
    inputs = iter(["20", "10", "10", "20", "12", "18", "15"])
    attempts = level_2.run_number_guesser(
        input_fn=lambda _: next(inputs),
        output_fn=outputs.append,
        target=15,
    )
    assert attempts == 3
    joined = "\n".join(outputs).lower()
    assert "too low" in joined
    assert "too high" in joined


def test_password_strength_checker():
    weak = level_2.evaluate_password_strength("abc")
    assert weak["strength"] == "Weak"
    assert weak["score"] < 3
    assert len(weak["feedback"]) >= 3

    moderate = level_2.evaluate_password_strength("Abcdef12")
    assert moderate["strength"] in {"Moderate", "Strong"}
    assert moderate["checks"]["has_upper"] is True
    assert moderate["checks"]["has_digit"] is True
    assert moderate["checks"]["has_special"] is False

    strong = level_2.evaluate_password_strength("Cognifyz!2026")
    assert strong["strength"] == "Very Strong"
    assert strong["score"] == strong["max_score"]
    assert strong["feedback"] == []

    spaced = level_2.evaluate_password_strength("Cognifyz! 2026")
    assert spaced["checks"]["no_whitespace"] is False
    assert spaced["strength"] == "Weak"

    with pytest.raises(TypeError):
        level_2.evaluate_password_strength(12345)  # type: ignore[arg-type]


def test_fibonacci_sequence():
    assert level_2.generate_fibonacci(0) == []
    assert level_2.generate_fibonacci(1) == [0]
    assert level_2.generate_fibonacci(2) == [0, 1]
    assert level_2.generate_fibonacci(7) == [0, 1, 1, 2, 3, 5, 8]
    with pytest.raises(ValueError):
        level_2.generate_fibonacci(-1)
    with pytest.raises(TypeError):
        level_2.generate_fibonacci(True)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        level_2.generate_fibonacci(3.5)  # type: ignore[arg-type]


def test_count_words_in_file_alphabetical_and_unicode(tmp_path):
    sample = tmp_path / "words.txt"
    sample.write_text("Don’t—stop! Zebra apple, APPLE don't zebra.", encoding="utf-8")
    counts = level_2.count_words_in_file(sample)
    assert counts == [
        ("apple", 2),
        ("don't", 2),
        ("stop", 1),
        ("zebra", 2),
    ]

    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    assert level_2.count_words_in_file(empty) == []

    with pytest.raises(FileNotFoundError):
        level_2.count_words_in_file(tmp_path / "missing.txt")


def test_default_sample_text_exists_and_parses():
    counts = level_2.count_words_in_file(level_2.DEFAULT_SAMPLE_TEXT)
    assert len(counts) > 5
    words = [word for word, _ in counts]
    assert words == sorted(words)


def test_level_2_interactive_wrappers_and_cli(tmp_path):
    outputs: list[str] = []
    inputs = iter(["Strong!2026"])
    level_2.run_password_checker(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("strong" in line.lower() for line in outputs)

    outputs.clear()
    inputs = iter(["6"])
    level_2.run_fibonacci(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("0, 1, 1, 2, 3, 5" in line for line in outputs)

    sample = tmp_path / "note.txt"
    sample.write_text("Beta alpha beta", encoding="utf-8")
    outputs.clear()
    inputs = iter([str(sample)])
    level_2.run_file_word_counter(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    joined = "\n".join(outputs).lower()
    assert "alpha" in joined and "beta" in joined

    assert level_2.main(["--task", "0"]) == 0
