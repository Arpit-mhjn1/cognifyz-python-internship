# Cognifyz Python Development Internship Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement all 13 Python Development internship tasks from `Python Development.pdf` across three standalone level modules (`level_1.py`, `level_2.py`, `level_3.py`) with bundled offline sample assets, interactive demo menus, CLI flags, and automated `pytest` tests.

**Architecture:** Each level lives in its own root script (`level_1.py`, `level_2.py`, `level_3.py`) where pure/reusable domain functions are separated from thin interactive prompt loops (using injectable `input_fn` / `output_fn`) and dispatched via both an interactive numbered menu and `--task <N>` CLI flags. Level 3 includes offline sample inputs under `sample_data/`, outputs artifacts into `outputs/` on demand, and keeps every task deterministic in automated tests.

**Tech Stack:** Python 3.14.4, Standard Library (`re`, `collections`, `random`, `pathlib`, `hashlib`, `shutil`, `argparse`, `json`, `csv`, `math`), `requests` (2.34.2), `beautifulsoup4` + `lxml` (6.1.1), `pandas` (3.0.5), `plotly` (6.9.0), `matplotlib` (3.11.2), `seaborn` (0.13.2), `pytest` (9.1.1).

**Spec:** [2026-12-19-cognifyz-python-internship-design.md](file:///C:/Users/mahaj/.gemini/antigravity/scratch/cognifyz-python-internship/docs/superpowers/specs/2026-12-19-cognifyz-python-internship-design.md)

## Global Constraints

- Python Runtime: Python 3.14.4.
- Pre-installed Packages: `requests` (2.34.2), `lxml` (6.1.1), `pandas` (3.0.5), `matplotlib` (3.11.2), `seaborn` (0.13.2), `plotly` (6.9.0), `pytest` (9.1.1), `pytest-cov` (7.1.0); install `beautifulsoup4` via `pip` so Level 3 Task 1 directly uses `from bs4 import BeautifulSoup`.
- Original Email Validation: Never rely on third-party validation packages (`email-validator`) to replace writing the email validator logic itself.
- Separate File Per Level: Keep `level_1.py`, `level_2.py`, and `level_3.py` as separate files at the project root `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`.
- Non-blocking Testability: Separate pure/reusable task logic from interactive `input()` loops (injectable `input_fn`/`output_fn`), and never block automated tests on `input()` or live internet access.
- Automation Safety: Never allow Level 3 Task 3 to destructively modify or delete arbitrary user folders; organize safely with `dry_run` support, collision-safe renaming, and `automation_manifest.json` undo.
- Git Initialization: Optional (no remote repository requested).

## Review Focus

- **Non-finite floats and boolean inputs in `convert_temperature` and `calculate`:** Passing `bool` (`True`/`False`, which subclass `int` in Python) or `float('nan')` / `float('inf')` / `float('-inf')` must raise `ValueError` or `TypeError` cleanly rather than treating `True` as `1` or returning `"nan"`/`"inf"`. (Pinned in Task 1.)
- **Tricky malformed email addresses in `is_valid_email`:** Leading/trailing whitespace, consecutive dots in local or domain (`a..b@x.com`, `a@b..com`), trailing/leading dots or hyphens (`a@b-.com`), purely numeric TLDs (`a@b.123`), and oversized local (>64) or total (>254) lengths must return `False`. (Pinned in Task 1.)
- **Unicode punctuation, smart apostrophes, and empty files in `count_words_in_file`:** Empty `0`-byte files must return `[]` without error, and text with smart quotes/em-dashes (`"Don’t—stop! don't"`) must normalize cleanly without attaching punctuation to words. (Pinned in Task 2.)
- **Arbitrary minimal CSVs in `build_interactive_dashboard` and `build_static_summary`:** CSVs with only a single numeric column, missing `NaN` values, or no categorical/date columns must still render valid Plotly `.html` and Matplotlib/Seaborn `.png` outputs without crashing on correlation matrices or 2-column scatter plots. (Pinned in Task 4.)
- **Duplicate filenames, filename collisions, and partial-existing files during `organize_directory` and `undo_organization`:** Two files with the same name but different contents must not overwrite each other (collision suffix `_1`), exact duplicate content must move safely into `Duplicates/`, and `undo_organization` must skip/suffix safely rather than overwriting a newly created file at the original path. (Pinned in Task 5.)

---

### Task 1: Project Dependencies & Level 1 Module (`level_1.py` Tasks 1–5)

**Files:**
- Create: `pyproject.toml`
- Create: `requirements.txt`
- Create: `level_1.py`
- Create: `tests/test_level_1.py`

**Interfaces:**
- Consumes: Python standard library only (`math`, `re`, `argparse`, `sys`).
- Produces (`level_1.py`):
  - `reverse_string(text: str) -> str`
  - `convert_temperature(value: float, unit: str) -> tuple[float, str]`
  - `validate_email_with_reason(email: str) -> tuple[bool, str]`
  - `is_valid_email(email: str) -> bool`
  - `calculate(a: float, b: float, operator: str) -> float`
  - `is_palindrome(text: str) -> bool`
  - `run_task_1(...)` through `run_task_5(...)` accepting `input_fn=input, output_fn=print`
  - `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Write failing tests for Level 1 tasks (including Review Focus edge cases)**

Create `tests/test_level_1.py` with tests covering:
```python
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
    assert val == pytest.approx(32.0) and unit == "F"
    val, unit = level_1.convert_temperature(212, "fahrenheit")
    assert val == pytest.approx(100.0) and unit == "C"
    val, unit = level_1.convert_temperature(-40, "°c")
    assert val == pytest.approx(-40.0) and unit == "F"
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
    inputs = iter(["10", "0", "/"])
    level_1.run_task_4(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("zero" in line.lower() for line in outputs)

    exit_code = level_1.main(["--task", "0"])
    assert exit_code == 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_level_1.py -v` (inside `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`)
Expected: FAIL with `ModuleNotFoundError: No module named 'level_1'`.

- [ ] **Step 3: Create `pyproject.toml`, `requirements.txt`, and implement `level_1.py`**

- Write `pyproject.toml` configuring `[tool.pytest.ini_options]` with `pythonpath = ["."]` and `testpaths = ["tests"]` so `pytest` resolves root modules cleanly.
- Write `requirements.txt` listing `beautifulsoup4>=4.12.0`, `requests>=2.31.0`, `lxml>=5.0.0`, `pandas>=2.2.0`, `matplotlib>=3.8.0`, `seaborn>=0.13.0`, `plotly>=5.20.0`, `pytest>=8.0.0`.
- Implement `level_1.py` with:
  - A shared numeric validator helper `_validate_real_number(value: Any, name: str) -> float` that rejects `bool` (`TypeError`), non-numeric (`TypeError`), and non-finite `math.isnan` / `math.isinf` (`ValueError`).
  - `reverse_string(text: str) -> str`
  - `convert_temperature(value: float, unit: str) -> tuple[float, str]` normalizing `"c"`, `"celsius"`, `"°c"` and `"f"`, `"fahrenheit"`, `"°f"`, enforcing `>= -273.15` for Celsius and `>= -459.67` for Fahrenheit.
  - `validate_email_with_reason(email: str) -> tuple[bool, str]` and `is_valid_email(email: str) -> bool` using stdlib regex/structural rules (<=254 total, no whitespace, single `@`, 1..64 local `[A-Za-z0-9._+-]` without leading/trailing/consecutive dots, domain labels 1..63 `[A-Za-z0-9-]` without leading/trailing hyphens or empty labels, at least two labels, TLD >= 2 chars containing at least one letter).
  - `calculate(a: float, b: float, operator: str) -> float` for `+`, `-`, `*`, `/`, `%`.
  - `is_palindrome(text: str) -> bool` normalizing alphanumeric lowercase characters and returning `False` when no alphanumeric characters exist.
  - `run_task_1`..`run_task_5` with `input_fn`/`output_fn` and clear error formatting, plus `main(argv)` supporting `--task {0,1,2,3,4,5}` (`0` immediately exits cleanly for smoke check, `1..5` runs that task, omitting `--task` runs an interactive menu loop).

- [ ] **Step 4: Run tests and CLI smoke verification**

Run: `pytest tests/test_level_1.py -v`
Expected: PASS (all 6 test functions pass).
Run: `python level_1.py --help`
Expected: Exit code 0 with CLI usage output.

---

### Task 2: Level 2 Module & Sample Text (`level_2.py` Tasks 1–5)

**Files:**
- Create: `sample_data/sample_text.txt`
- Create: `level_2.py`
- Create: `tests/test_level_2.py`

**Interfaces:**
- Consumes: Python standard library (`random`, `re`, `string`, `collections`, `pathlib`, `argparse`, `sys`).
- Produces (`level_2.py`):
  - `play_guessing_round(low: int, high: int, target: int | None = None, input_fn=input, output_fn=print) -> int`
  - `run_guessing_game(input_fn=input, output_fn=print, target: int | None = None) -> int`
  - `run_number_guesser(input_fn=input, output_fn=print, target: int | None = None) -> int`
  - `evaluate_password_strength(password: str) -> dict[str, Any]`
  - `generate_fibonacci(terms: int) -> list[int]`
  - `count_words_in_file(file_path: str | Path) -> list[tuple[str, int]]`
  - `run_password_checker(...)`, `run_fibonacci(...)`, `run_file_word_counter(...)`
  - `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Write failing tests for Level 2 tasks (including Review Focus edge cases)**

Create `tests/test_level_2.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_level_2.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'level_2'`.

- [ ] **Step 3: Create `sample_data/sample_text.txt` and implement `level_2.py`**

- Create `sample_data/sample_text.txt` with ~60–100 words of realistic prose including repeated words, punctuation, contractions, and mixed case so Task 5 produces an informative alphabetical table out of the box.
- Implement `level_2.py` with:
  - `DEFAULT_SAMPLE_TEXT = Path(__file__).resolve().parent / "sample_data" / "sample_text.txt"`
  - `play_guessing_round(low: int, high: int, target: int | None = None, input_fn=input, output_fn=print) -> int`: generates `random.randint(low, high)` when `target is None`, validates `target` bounds if supplied, loops reading guesses, handles non-int input and out-of-range guesses without incrementing valid guess attempts on malformed inputs, prints `"Too low!"` / `"Too high!"`, and reports attempts when guessed.
  - `run_guessing_game` (1 to 100) and `run_number_guesser` (prompts for `low` and `high` ensuring `low < high`, then delegates to `play_guessing_round`).
  - `evaluate_password_strength(password: str) -> dict[str, Any]`: checks `min_length` (`>= 8`), `bonus_length` (`>= 12`), `has_upper`, `has_lower`, `has_digit`, `has_special` (`string.punctuation`), `no_whitespace`; scores 0–6 (`max_score = 6`); if `not no_whitespace`, caps `strength` at `"Weak"` and adds whitespace removal feedback; otherwise `<= 2 -> "Weak"`, `3–4 -> "Moderate"`, `5 -> "Strong"`, `6 -> "Very Strong"`.
  - `generate_fibonacci(terms: int) -> list[int]`
  - `count_words_in_file(file_path: str | Path) -> list[tuple[str, int]]`: normalizes curly apostrophes (`\u2019`, `\u2018`) to `'`, extracts tokens with `r"[a-z0-9]+(?:'[a-z0-9]+)?"`, returns sorted `(word, count)` tuples.
  - Interactive wrappers + `main(argv)` supporting `--task {0..5}` and interactive menu.

- [ ] **Step 4: Run tests and CLI smoke verification**

Run: `pytest tests/test_level_2.py -v`
Expected: PASS (all 6 test functions pass).
Run: `python level_2.py --task 0`
Expected: Exit code 0.

---

### Task 3: Level 3 Task 1 — BeautifulSoup Web Scraper (`level_3.py` part 1 + `sample_data/books_sample.html`)

**Files:**
- Create: `sample_data/books_sample.html`
- Create: `level_3.py` (Scraper section + shared output helpers)
- Create: `tests/test_level_3.py`

**Interfaces:**
- Consumes: `requests`, `bs4.BeautifulSoup`, `lxml` / `html.parser`, `csv`, `json`, `urllib.parse`, `pathlib`.
- Produces (`level_3.py`):
  - `DEFAULT_SAMPLE_HTML: Path`
  - `DEFAULT_OUTPUT_DIR: Path`
  - `fetch_html(source: str, timeout: int = 10) -> str`
  - `scrape_books(html: str, base_url: str = "") -> list[dict[str, Any]]`
  - `scrape_generic_page(html: str, url: str = "") -> dict[str, Any]`
  - `scrape_target(source: str = ..., output_dir: str | Path = DEFAULT_OUTPUT_DIR, timeout: int = 10) -> dict[str, Any]`

- [ ] **Step 1: Install `beautifulsoup4` if missing and verify import**

Run (outside sandbox if pip requires network): `python -m pip install beautifulsoup4`
Verify: `python -c "import bs4; print(bs4.__version__)"`
Expected: Prints installed `bs4` version cleanly.

- [ ] **Step 2: Write failing tests for Web Scraper in `tests/test_level_3.py`**

```python
import csv
import json
import pytest
import level_3


def test_scrape_books_from_sample_html_and_export(tmp_path):
    html = level_3.fetch_html(str(level_3.DEFAULT_SAMPLE_HTML))
    books = level_3.scrape_books(html, base_url="https://books.toscrape.com/")
    assert len(books) >= 6
    first = books[0]
    assert {"title", "price", "rating", "availability", "link"} <= set(first.keys())
    assert first["title"]
    assert first["price"].startswith("£")
    assert first["link"].startswith("https://books.toscrape.com/")

    result = level_3.scrape_target(str(level_3.DEFAULT_SAMPLE_HTML), output_dir=tmp_path)
    assert result["mode"] == "books"
    assert len(result["records"]) == len(books)
    json_path = tmp_path / "scraped_books.json"
    csv_path = tmp_path / "scraped_books.csv"
    assert json_path.exists() and csv_path.exists()
    loaded_json = json.loads(json_path.read_text(encoding="utf-8"))
    assert len(loaded_json) == len(books)
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == len(books)


def test_scrape_generic_html_fallback(tmp_path):
    html_file = tmp_path / "article.html"
    html_file.write_text(
        "<html><head><title>Demo Page</title></head>"
        "<body><h1>Welcome</h1><h2>Details</h2>"
        "<p>First paragraph.</p><p>Second paragraph.</p>"
        "<a href='https://example.org/docs'>Docs</a></body></html>",
        encoding="utf-8",
    )
    result = level_3.scrape_target(str(html_file), output_dir=tmp_path)
    assert result["mode"] == "generic"
    data = result["data"]
    assert data["title"] == "Demo Page"
    assert any(h["text"] == "Welcome" and h["level"] == "h1" for h in data["headings"])
    assert any(link["href"] == "https://example.org/docs" for link in data["links"])
    assert data["paragraph_count"] == 2
    assert (tmp_path / "scraped_page.json").exists()


def test_fetch_html_missing_local_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        level_3.fetch_html(str(tmp_path / "does_not_exist.html"))
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest tests/test_level_3.py -k "scrape or fetch_html" -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'level_3'`.

- [ ] **Step 4: Create `sample_data/books_sample.html` and implement Scraper functions in `level_3.py`**

- Create `sample_data/books_sample.html` modeled faithfully after `books.toscrape.com` containing 8 `article.product_pod` entries with `h3 > a[title][href]`, `p.star-rating <Word>`, `p.price_color`, and `p.instock.availability`.
- Implement in `level_3.py`:
  - `fetch_html(source: str, timeout: int = 10) -> str`: HTTP/HTTPS via `requests.get(source, headers={"User-Agent": ...}, timeout=timeout)` + `raise_for_status()`, or local file read via `Path(source).read_text(encoding="utf-8")`.
  - `scrape_books(html: str, base_url: str = "") -> list[dict[str, Any]]`: uses `BeautifulSoup(html, "lxml")` (falling back to `"html.parser"` if needed), parses `article.product_pod`, maps rating class (`One`..`Five`) to `"1/5"`..`"5/5"`, resolves relative links with `urllib.parse.urljoin` when `base_url` is set.
  - `scrape_generic_page(html: str, url: str = "") -> dict[str, Any]`: extracts `<title>`, `h1`–`h3`, `a[href]`, and `paragraph_count`.
  - `scrape_target(...) -> dict[str, Any]`: auto-detects `article.product_pod` vs generic HTML, writes `scraped_books.json` + `scraped_books.csv` (or `scraped_page.json`), and returns summary metadata + file paths.

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_level_3.py -k "scrape or fetch_html" -v`
Expected: PASS (all 3 scraper test functions pass).

---

### Task 4: Level 3 Task 2 — Interactive Data Visualization Tool (`level_3.py` part 2 + `sample_data/sales_sample.csv`)

**Files:**
- Create: `sample_data/sales_sample.csv`
- Modify: `level_3.py`
- Modify: `tests/test_level_3.py`

**Interfaces:**
- Consumes: `pandas`, `plotly.graph_objects`, `plotly.subplots.make_subplots`, `matplotlib` (`Agg` backend), `seaborn`, `pathlib`, `webbrowser`.
- Produces (`level_3.py`):
  - `DEFAULT_SAMPLE_CSV: Path`
  - `load_dataset(csv_path: str | Path) -> pd.DataFrame`
  - `build_interactive_dashboard(df: pd.DataFrame, output_html: str | Path, title: str = "Dataset Interactive Dashboard") -> Path`
  - `build_static_summary(df: pd.DataFrame, output_png: str | Path, title: str = "Dataset Summary Charts") -> Path`
  - `run_visualization_tool(csv_path: str | Path = DEFAULT_SAMPLE_CSV, output_dir: str | Path = DEFAULT_OUTPUT_DIR, open_browser: bool = False) -> dict[str, Path]`

- [ ] **Step 1: Write failing tests for Data Visualization Tool (including Review Focus minimal CSV edge case)**

Append to `tests/test_level_3.py`:
```python
def test_visualization_tool_with_sample_csv(tmp_path):
    outputs = level_3.run_visualization_tool(
        csv_path=level_3.DEFAULT_SAMPLE_CSV,
        output_dir=tmp_path,
        open_browser=False,
    )
    html_path = outputs["html"]
    png_path = outputs["png"]
    assert html_path.exists() and html_path.stat().st_size > 1000
    assert png_path.exists() and png_path.stat().st_size > 1000
    html_text = html_path.read_text(encoding="utf-8")
    assert "plotly" in html_text.lower()


def test_visualization_tool_minimal_single_numeric_csv_with_nans(tmp_path):
    csv_file = tmp_path / "minimal.csv"
    csv_file.write_text("Score\n10\n20\n\n35\n40\n", encoding="utf-8")
    outputs = level_3.run_visualization_tool(
        csv_path=csv_file,
        output_dir=tmp_path,
        open_browser=False,
    )
    assert outputs["html"].exists() and outputs["html"].stat().st_size > 500
    assert outputs["png"].exists() and outputs["png"].stat().st_size > 500


def test_load_dataset_rejects_empty_or_missing(tmp_path):
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("A,B\n", encoding="utf-8")
    with pytest.raises(ValueError):
        level_3.load_dataset(empty_csv)
    with pytest.raises(FileNotFoundError):
        level_3.load_dataset(tmp_path / "missing.csv")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_level_3.py -k "visualization or load_dataset" -v`
Expected: FAIL with `AttributeError: module 'level_3' has no attribute 'run_visualization_tool'`.

- [ ] **Step 3: Create `sample_data/sales_sample.csv` and implement Visualization functions in `level_3.py`**

- Create `sample_data/sales_sample.csv` with 36 rows across 12 months (`2026-01`..`2026-12`), 3–4 `Region`s, 3 `Category` values, `Product`, `Units_Sold`, `Revenue`, `Profit`.
- Implement in `level_3.py`:
  - `matplotlib.use("Agg")` configured cleanly before `import matplotlib.pyplot as plt` and `import seaborn as sns`.
  - `load_dataset(csv_path: str | Path) -> pd.DataFrame`: parses CSV, parses any date-like string column cleanly where applicable, raises `FileNotFoundError` if missing and `ValueError` if `df.empty`.
  - `build_interactive_dashboard(df, output_html, title)`: builds a 2x2 Plotly `make_subplots` figure adapting dynamically across 0, 1, or 2+ numeric columns (categorical value-count bars when 0 numeric columns; trend/index line, category bar, histogram/box, and scatter or correlation heatmap when numeric columns exist), saves standalone HTML via `fig.write_html(str(output_html), include_plotlyjs="cdn")`.
  - `build_static_summary(df, output_png, title)`: builds a 1x2 Seaborn/Matplotlib summary figure (handling single numeric column / NaNs gracefully without failing `sns.heatmap` or scatter), saves PNG at 150 DPI, and closes the figure via `plt.close(fig)`.
  - `run_visualization_tool(...) -> dict[str, Path]`

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_level_3.py -k "visualization or load_dataset" -v`
Expected: PASS (all 3 visualization tests pass).

---

### Task 5: Level 3 Task 3 — Task Automation, CLI Menu & README (`level_3.py` part 3 + `README.md`)

**Files:**
- Modify: `level_3.py`
- Modify: `tests/test_level_3.py`
- Create: `README.md`

**Interfaces:**
- Consumes: Python standard library (`hashlib`, `shutil`, `json`, `csv`, `datetime`, `pathlib`, `argparse`, `webbrowser`).
- Produces (`level_3.py` & `README.md`):
  - `prepare_demo_inbox(target_dir: str | Path) -> Path`
  - `organize_directory(target_dir: str | Path, dry_run: bool = False) -> dict[str, Any]`
  - `undo_organization(manifest_path: str | Path) -> dict[str, Any]`
  - `run_task_1(...)`, `run_task_2(...)`, `run_task_3(...)` accepting `input_fn=input, output_fn=print`
  - `main(argv: list[str] | None = None) -> int`
  - `README.md` with setup, structure, CLI usage, and sample test commands.

- [ ] **Step 1: Write failing tests for Task Automation & Level 3 CLI (including Review Focus collision & undo tests)**

Append to `tests/test_level_3.py`:
```python
def test_organize_directory_dry_run_duplicates_collisions_and_undo(tmp_path):
    inbox = level_3.prepare_demo_inbox(tmp_path / "demo_inbox")
    initial_files = sorted(p.name for p in inbox.iterdir() if p.is_file())
    assert len(initial_files) >= 7

    dry_summary = level_3.organize_directory(inbox, dry_run=True)
    assert dry_summary["dry_run"] is True
    assert dry_summary["moved_count"] >= 6
    assert dry_summary["duplicate_count"] >= 1
    # Dry run must leave files untouched
    assert sorted(p.name for p in inbox.iterdir() if p.is_file()) == initial_files

    run_summary = level_3.organize_directory(inbox, dry_run=False)
    assert run_summary["dry_run"] is False
    manifest_path = run_summary["manifest_path"]
    assert manifest_path.exists()
    assert run_summary["report_path"].exists()
    assert run_summary["log_csv_path"].exists()
    assert (inbox / "Duplicates").is_dir()

    # Collision check: add a different file with the same name as an already-organized file
    collision_file = inbox / "notes.txt"
    collision_file.write_text("Brand new distinct notes content!", encoding="utf-8")
    second_run = level_3.organize_directory(inbox, dry_run=False)
    assert second_run["moved_count"] == 1
    doc_files = sorted(p.name for p in (inbox / "Documents").iterdir())
    assert "notes.txt" in doc_files and "notes_1.txt" in doc_files

    # Undo check: ensure undo restores without overwriting if a new file exists at original path
    (inbox / "notes.txt").write_text("Keep me intact", encoding="utf-8")
    undo_result = level_3.undo_organization(second_run["manifest_path"])
    assert undo_result["restored_count"] >= 1
    assert (inbox / "notes.txt").read_text(encoding="utf-8") == "Keep me intact"
    assert (inbox / "notes_1.txt").read_text(encoding="utf-8") == "Brand new distinct notes content!"


def test_level_3_cli_smoke():
    assert level_3.main(["--task", "0"]) == 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_level_3.py -k "organize_directory or cli_smoke" -v`
Expected: FAIL with `AttributeError: module 'level_3' has no attribute 'prepare_demo_inbox'`.

- [ ] **Step 3: Implement Automation functions & CLI in `level_3.py` and create `README.md`**

- Implement in `level_3.py`:
  - Extension map (`Documents`, `Images`, `Data`, `Code`, `Archives`, `Media`, `Other`), excluding hidden files (`.name.startswith(".")`) and generated artifacts (`automation_manifest.json`, `automation_report.md`, `automation_log.csv`).
  - `_sha256_file(path: Path) -> str` and `_unique_destination(dest_dir: Path, filename: str) -> Path` appending `_1`, `_2`, ... on collision.
  - `prepare_demo_inbox(target_dir)`: creates 7+ realistic sample files across categories—explicitly including `notes.txt` (`Documents`), `summary.docx`, `banner.png`, `metrics.csv`, `script.py`, `backup.zip`, and an exact byte-identical copy `notes_copy.txt`—so duplicate detection and collision tests are deterministic.
  - `organize_directory(target_dir, dry_run=False)`: computes hashes against both current root files and already-organized category subdirectories so subsequent runs detect duplicates and handle filename collisions without overwriting! When `dry_run=False`, performs `shutil.move`, writes `automation_manifest.json`, `automation_report.md`, and `automation_log.csv`, and cleans empty directories only on undo if safe.
  - `undo_organization(manifest_path)`: restores moves listed in `automation_manifest.json` using `_unique_destination` at the restore target so existing files are never overwritten, removes empty created category folders if empty, and removes/archives the manifest cleanly.
  - Interactive runners (`run_task_1`, `run_task_2`, `run_task_3`) and `main(argv)` with `--task {0,1,2,3}` and interactive menu.
- Create `README.md` documenting project overview, directory layout, setup (`pip install -r requirements.txt`), running each level (`python level_1.py`, `python level_2.py`, `python level_3.py`), and running `pytest`.

- [ ] **Step 4: Run full project test suite & CLI verification**

Run: `pytest -v` (in `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`)
Expected: All tests across `tests/test_level_1.py`, `tests/test_level_2.py`, and `tests/test_level_3.py` pass with 0 failures and 0 skipped assertions.
Run: `python level_1.py --task 0; python level_2.py --task 0; python level_3.py --task 0`
Expected: All three scripts exit with code 0 cleanly.
