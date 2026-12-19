# Cognifyz Python Development Internship (All 3 Levels / 13 Tasks)

Complete implementation of all 13 Python Development internship tasks from `Python Development.pdf`, organized into one standalone file per level (`level_1.py`, `level_2.py`, `level_3.py`) with bundled offline sample inputs and automated `pytest` coverage.

## Project Structure

```text
cognifyz-python-internship/
├── level_1.py          # Level 1 (Tasks 1–5): String reversal, temp conversion, email validator, calculator, palindrome
├── level_2.py          # Level 2 (Tasks 1–5): Guessing games, password strength, Fibonacci, file word count
├── level_3.py          # Level 3 (Tasks 1–3): Web scraper, Plotly/Seaborn visualization, directory automation
├── sample_data/
│   ├── sample_text.txt
│   ├── books_sample.html
│   └── sales_sample.csv
├── tests/
│   ├── test_level_1.py
│   ├── test_level_2.py
│   └── test_level_3.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Setup

```powershell
python -m pip install -r requirements.txt
```

## Running Each Level

Launch an interactive task menu for walkthrough demos:

```powershell
python level_1.py
python level_2.py
python level_3.py
```

Or run a specific task directly with `--task`:

```powershell
python level_1.py --task 1
python level_2.py --task 3
python level_3.py --task 2
```

## Tasks Summary

### Level 1 (`level_1.py`)
1. **String Reversal:** `reverse_string(text)` reverses any string cleanly.
2. **Temperature Conversion:** `convert_temperature(value, unit)` converts between Celsius and Fahrenheit with absolute-zero guards.
3. **Email Validator:** `is_valid_email(email)` validates format, local/domain constraints, hyphens, consecutive dots, and TLD rules using the Python standard library.
4. **Calculator Program:** `calculate(a, b, operator)` handles `+`, `-`, `*`, `/`, `%` with zero-division and non-finite input checks.
5. **Palindrome Checker:** `is_palindrome(text)` handles words, phrases, and alphanumeric sequences case-insensitively.

### Level 2 (`level_2.py`)
1. **Guessing Game (1–100):** Random target with `Too low!` / `Too high!` hints and valid-attempt counting.
2. **Number Guesser:** Custom `[low, high]` bounds with range validation and hint loop.
3. **Password Strength Checker:** `evaluate_password_strength(password)` scores length (`>= 8`, `>= 12`), case, digits, punctuation, and whitespace.
4. **Fibonacci Sequence:** `generate_fibonacci(terms)` generates `terms` Fibonacci numbers iteratively.
5. **File Manipulation:** `count_words_in_file(file_path)` counts words and displays them alphabetically (defaults to `sample_data/sample_text.txt`).

### Level 3 (`level_3.py`)
1. **Web Scraper:** Uses `BeautifulSoup` and `requests` to parse `books.toscrape.com`-style product listings or fall back to generic page extraction (titles, headings, links, paragraphs), exporting CSV and JSON to `outputs/`. Defaults to `sample_data/books_sample.html` for offline demos.
2. **Data Visualization Tool:** Loads any CSV (defaults to `sample_data/sales_sample.csv`) and outputs an interactive 4-panel **Plotly** HTML dashboard plus a **Seaborn/Matplotlib** summary PNG in `outputs/`.
3. **Task Automation:** Safely organizes cluttered directories into categorized folders, isolates SHA-256 duplicates into `Duplicates/`, prevents overwrites on filename collisions, writes Markdown/CSV audit logs, and supports full restoration via `undo_organization(manifest_path)`.

## Running Tests

```powershell
python -m pytest -v
```
"# cognifyz-python-internship" 
