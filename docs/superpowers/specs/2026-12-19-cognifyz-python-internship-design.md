# Cognifyz Python Development Internship — Design Specification

**Date:** 2026-12-19  
**Source Spec:** `C:\Users\mahaj\Downloads\Python Development.pdf`  
**Target Directory:** `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`

---

## 1. Intent & Why

Complete all **13 Python Development internship tasks** across Level 1, Level 2, and Level 3 from the Cognifyz Technologies internship brief, producing clean, original, well-documented, runnable Python code suitable for:
1. Submitting separate per-level files when the Cognifyz submission form opens.
2. Recording a live terminal/UI walkthrough video for LinkedIn demonstrating all completed tasks cleanly.

Although the PDF only requires completing any 2 of the 3 levels, the user explicitly chose to complete **all 13 tasks** across all 3 levels.

---

## 2. Goals, Non-Goals & Anti-Goals

### Goals
- Implement all 5 Level 1 tasks, all 5 Level 2 tasks, and all 3 Level 3 tasks cleanly in three separate level files (`level_1.py`, `level_2.py`, `level_3.py`).
- Separate pure/reusable task logic from interactive `input()` loops so every task can both run interactively in a demo and be automatically verified by `pytest`.
- Ensure Level 3 tasks work both interactively with real inputs/URLs/CSVs and deterministically offline using bundled sample assets under `sample_data/`.
- Provide clear error handling for malformed user inputs, missing files, division/modulo by zero, and network failures.

### Non-Goals
- No web frontend or Streamlit/GUI application (CLI + generated HTML/PNG visualization outputs only).
- No Scrapy multi-spider project scaffolding (BeautifulSoup is sufficient and fits inside `level_3.py`).
- No automatic Git commits/pushes or LinkedIn posting/video recording.

### Anti-Goals
- Never rely on third-party validation packages (`email-validator`) to replace writing the email validator logic itself—Cognifyz emphasizes original implementation and academic integrity.
- Never allow the automation task (Level 3 Task 3) to destructively modify or delete arbitrary user folders; organize safely with dry-run support, collision-safe renaming, and an undo manifest.
- Never block automated test runs on `input()` or live external internet access.

---

## 3. Constraints

- **Python Runtime:** Python 3.14.4 (already installed on the machine).
- **Pre-installed Packages:** `requests` (2.34.2), `lxml` (6.1.1), `pandas` (3.0.5), `matplotlib` (3.11.2), `seaborn` (0.13.2), `plotly` (6.9.0), `pytest` (9.1.1), `pytest-cov` (7.1.0).
- **Additional Package (Our Call):** Install `beautifulsoup4` via `pip` so Level 3 Task 1 directly uses `BeautifulSoup` as explicitly named in the PDF, with `lxml` / `html.parser` as parser backend. (Stdlib `html.parser` fallback or parser selection handled cleanly; `requirements.txt` will pin/list `beautifulsoup4`, `requests`, `lxml`, `pandas`, `matplotlib`, `seaborn`, `plotly`, `pytest`.)
- **PDF Submission Rule:** Keep a **separate file for each level** (`level_1.py`, `level_2.py`, `level_3.py`) at the project root.
- **No Active Workspace:** Project lives at `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`.

---

## 4. Approaches Considered

1. **Approach 1 — Three Self-Contained Level Files + Sample Data & Tests (Selected by User):**
   - `level_1.py`, `level_2.py`, and `level_3.py` at the project root, with `sample_data/`, `tests/`, `requirements.txt`, and `README.md`.
   - *Trade-offs:* Literally follows the PDF's "separate file of each level" instruction and keeps submission/demo simple, while each level file holds 3–5 tasks (~200–400 lines) rather than one tiny file per task.
2. **Approach 2 — 13 Individual Task Scripts + Thin Level Wrappers:**
   - Separate `level_1/task_1_...py` through `level_3/task_3_...py` modules imported by `level_1.py`..`level_3.py`.
   - *Trade-offs:* Smaller individual scripts, but scatters files across folders contrary to the simple per-level file format.
3. **Approach 3 — Level Files + Streamlit Web UI:**
   - Adds `app.py` wrapping all 13 tasks in browser widgets.
   - *Trade-offs:* Adds UI boilerplate around console tasks and moves away from standard CLI Python scripts.

**Why Approach 1 fits best:** Matches the PDF submission rule 1:1, avoids unnecessary UI boilerplate, and keeps all 13 tasks modular and testable.

---

## 5. Decisions & Task Specifications

### Decisions Made by User
- **Scope:** Complete all 13 tasks across Level 1, Level 2, and Level 3.
- **Structure:** Approach 1 (three standalone level files at root + `sample_data/`, `tests/`, `README.md`, `requirements.txt`).
- **Level 3 Targets:** Approved proposed defaults (general-purpose tools with built-in demo datasets/HTML/sandbox).

### Decisions Made as Our Calls (Marked Explicitly)
- **Project folder name (Our Call):** `C:\Users\mahaj\.gemini\antigravity\scratch\cognifyz-python-internship`.
- **BeautifulSoup installation (Our Call):** Install `beautifulsoup4` into the Python environment so Level 3 Task 1 directly uses `from bs4 import BeautifulSoup` (as named in the PDF), rather than using raw `lxml.html` alone.
- **Dependency injection for interactive programs (Our Call):** Every interactive task accepts optional `input_fn=input` / `output_fn=print` (or exposes pure core functions + a thin CLI prompt wrapper) so `pytest` tests exercise both core logic and interactive loops cleanly without monkeypatching builtins globally.
- **CLI experience (Our Call):** Running `python level_1.py`, `python level_2.py`, or `python level_3.py` launches an interactive numbered task menu for walkthrough demos, and also supports `--task <1..N>` (plus non-interactive flags on `level_3.py`) for direct execution.
- **Git initialization (Our Call):** Leave Git initialization optional (no remote repo requested), or note only local directory delivery.

---

### Directory Layout

```text
cognifyz-python-internship/
├── level_1.py                  # Level 1 Tasks 1–5 + interactive menu CLI
├── level_2.py                  # Level 2 Tasks 1–5 + interactive menu CLI
├── level_3.py                  # Level 3 Tasks 1–3 + interactive menu & CLI flags
├── requirements.txt
├── README.md
├── sample_data/
│   ├── sample_text.txt         # Sample prose for Level 2 Task 5
│   ├── books_sample.html       # Offline HTML snapshot for Level 3 Task 1
│   └── sales_sample.csv        # Multi-column sales dataset for Level 3 Task 2
├── outputs/                    # Created on demand at runtime by Level 3 tasks (kept clean)
└── tests/
    ├── test_level_1.py
    ├── test_level_2.py
    └── test_level_3.py
```

---

### Level 1 (`level_1.py`) — 5 Tasks

1. **Task 1 — String Reversal**
   - `reverse_string(text: str) -> str`: Validates `isinstance(text, str)` (raises `TypeError` otherwise) and returns `text[::-1]` (e.g., `"hello"` -> `"olleh"`).
   - Interactive runner prompts for a string and prints the reversed output.

2. **Task 2 — Temperature Conversion**
   - `convert_temperature(value: float, unit: str) -> tuple[float, str]`:
     - Normalizes `unit` (`"c"`, `"celsius"`, `"°c"` -> Celsius; `"f"`, `"fahrenheit"`, `"°f"` -> Fahrenheit).
     - Validates below-absolute-zero physics limits (`< -273.15°C` or `< -459.67°F` raises `ValueError`).
     - Converts `C -> F` via `(value * 9 / 5) + 32` and `F -> C` via `(value - 32) * 5 / 9`, returning `(converted_value, target_unit_symbol)`.
   - Interactive runner prompts for temperature value and unit, validates errors without crashing, and displays formatted result to 2 decimal places.

3. **Task 3 — Email Validator**
   - `is_valid_email(email: str) -> bool` (plus optional `validate_email_with_reason(email: str) -> tuple[bool, str]` helper if helpful for CLI feedback):
     - Rejects non-strings, empty strings, leading/trailing/embedded whitespace, and lengths > 254.
     - Requires exactly one `@` splitting `local` (1–64 chars) and `domain` (<= 253 chars).
     - `local` rules: allowed `[A-Za-z0-9._+-]`, no leading/trailing `.`, no consecutive `..`.
     - `domain` rules: contains at least one `.`, split into labels of 1–63 chars matching `[A-Za-z0-9-]` with no leading/trailing `-`, no empty labels (`..`), and TLD length >= 2 containing alphabetic characters (not purely numeric).

4. **Task 4 — Calculator Program**
   - `calculate(a: float, b: float, operator: str) -> float`:
     - Supports `+`, `-`, `*`, `/`, `%`.
     - Raises `ZeroDivisionError` (with clear message) when dividing or taking modulo by `0`.
     - Raises `ValueError` for unsupported operators.
   - Interactive runner prompts for first number, operator, and second number, handling invalid numeric inputs and zero-division errors gracefully.

5. **Task 5 — Palindrome Checker**
   - `is_palindrome(text: str) -> bool`:
     - Validates `isinstance(text, str)` (raises `TypeError` otherwise).
     - Normalizes by keeping alphanumeric characters (`ch.lower() for ch in text if ch.isalnum()`), so both words (`"madam"`, `"racecar"`) and phrases (`"A man, a plan, a canal: Panama"`) work accurately.
     - Returns `False` if the normalized alphanumeric sequence is empty (e.g., `""` or punctuation-only `"..."` is not treated as a meaningful palindrome; our call, documented in docstring).

---

### Level 2 (`level_2.py`) — 5 Tasks

1. **Task 1 — Guessing Game (1 to 100)**
   - Uses a shared internal helper `_play_guessing_round(low: int, high: int, target: int | None = None, ...)` so `target` can be deterministic in tests while random (`random.randint(1, 100)`) in play.
   - Prompts user repeatedly until guessed, prints `"Too low! Try again."` or `"Too high! Try again."`, warns cleanly on non-integers or out-of-range guesses without crashing, and reports total valid attempts upon winning.

2. **Task 2 — Number Guesser (Specified Range)**
   - Prompts user for lower bound and upper bound (validating integers and ensuring `low < high`, re-prompting with clear feedback if `low >= high`).
   - Generates a random integer in `[low, high]` and runs the guessing loop with `"Too low!"` / `"Too high!"` feedback and attempt summary.

3. **Task 3 — Password Strength Checker**
   - `evaluate_password_strength(password: str) -> dict[str, Any]`:
     - Evaluates:
       - Minimum length (`>= 8` required for pass; `>= 12` earns an extra length point)
       - Uppercase letter (`A-Z`)
       - Lowercase letter (`a-z`)
       - Digit (`0-9`)
       - Special character (from `string.punctuation`, non-whitespace)
       - Absence of whitespace
     - Returns structured dict: `{"strength": "Weak"|"Moderate"|"Strong"|"Very Strong", "score": int, "max_score": int, "checks": {...}, "feedback": [...]}`.
     - Thresholds (Our Call): `score <= 2` -> `"Weak"`, `3–4` -> `"Moderate"`, `5` -> `"Strong"`, `6` (all 5 checks + length `>= 12` and no whitespace) -> `"Very Strong"`. (If whitespace is present, cap at `"Weak"` or deduct and add feedback.)
   - Interactive runner prompts for password input and prints checkmarks + actionable suggestions.

4. **Task 4 — Fibonacci Sequence**
   - `generate_fibonacci(terms: int) -> list[int]`:
     - Validates `isinstance(terms, int)` and `not isinstance(terms, bool)` and `terms >= 0` (raises `ValueError` for negative, `TypeError` for non-integer).
     - `0` -> `[]`, `1` -> `[0]`, `2` -> `[0, 1]`, `n > 2` -> standard iterative sequence `[0, 1, 1, 2, ...]`.
   - Interactive runner prompts the user for an integer number of terms, validates input, and prints the formatted sequence.

5. **Task 5 — File Manipulation (Word Frequency Counter)**
   - `count_words_in_file(file_path: str | Path) -> list[tuple[str, int]]`:
     - Reads UTF-8 text file (raises `FileNotFoundError` if missing).
     - Extracts lowercase words using regex `r"[a-z0-9]+(?:'[a-z0-9]+)?"` (handles punctuation cleanly and keeps contractions like `don't` intact).
     - Counts with `collections.Counter` and returns items sorted alphabetically by word: `sorted(counts.items(), key=lambda item: item[0])`.
   - Interactive runner prompts for file path (pressing Enter uses `sample_data/sample_text.txt`) and prints an aligned alphabetical table plus total/unique word summary.

---

### Level 3 (`level_3.py`) — 3 Tasks

1. **Task 1 — Build a Web Scraper (`BeautifulSoup`)**
   - **Core logic:**
     - `fetch_html(source: str, timeout: int = 10) -> str`: If `source` starts with `http://` or `https://`, fetches via `requests.get` with a polite `User-Agent` and `raise_for_status()`; otherwise treats `source` as a local `.html` file path.
     - `scrape_books(html: str, base_url: str = "") -> list[dict[str, Any]]`: Parses structured catalog cards (`article.product_pod` as used by `books.toscrape.com` and `sample_data/books_sample.html`), extracting `title`, `price`, `rating`, `availability`, and `link`.
     - `scrape_generic_page(html: str, url: str = "") -> dict[str, Any]`: Fallback/general extractor for arbitrary URLs—extracts page `<title>`, headings (`h1`–`h3`), hyperlinks (`a[href]`), and paragraph count.
     - Auto-detects `article.product_pod` if present; otherwise falls back to generic extraction so the scraper works both on the default books target (`https://books.toscrape.com/` or `sample_data/books_sample.html`) and any user-provided URL.
     - Exports scraped results to CSV and JSON in `outputs/` (`scraped_books.csv` / `scraped_books.json` or `scraped_page.json`).

2. **Task 2 — Create a Data Visualization Tool (`Plotly` + `Matplotlib`/`Seaborn`)**
   - **Core logic:**
     - `load_dataset(csv_path: str | Path) -> pd.DataFrame`: Reads CSV and validates non-empty dataframe.
     - `build_interactive_dashboard(df: pd.DataFrame, output_html: Path, title: str = ...) -> Path`:
       - Works on **any** CSV (automatically detects datetime/text, categorical, and numeric columns) and shines on bundled `sample_data/sales_sample.csv` (columns: `Date`, `Region`, `Category`, `Product`, `Units_Sold`, `Revenue`, `Profit`).
       - Generates a multi-panel interactive **Plotly** HTML file (`make_subplots` with hover tooltips, dropdown/legend filtering, interactive zoom/pan):
         1. Trend line chart (first date/category column vs primary numeric metric, grouped by secondary category if present)
         2. Category bar breakdown (top categories by primary numeric metric)
         3. Relationship scatter plot (first two numeric columns, colored by category when available)
         4. Distribution box/histogram or correlation heatmap across numeric columns
     - `build_static_summary(df: pd.DataFrame, output_png: Path) -> Path`:
       - Uses **Seaborn** + **Matplotlib** (`Agg` backend so headless/test execution works safely without GUI errors) to save a clean summary figure (`outputs/visualization_summary.png`).
     - Interactive runner lets the user supply a CSV path (defaulting to `sample_data/sales_sample.csv`), optionally opens the generated `.html` dashboard in the browser, and reports output file paths.

3. **Task 3 — Automate a Task (Safe File Organizer & Audit Report Generator)**
   - **Repetitive problem solved:** Cleaning up cluttered download/inbox folders by categorizing files into typed subdirectories, flagging duplicate files by SHA-256 content hash, and generating an executive audit report.
   - **Core logic:**
     - `prepare_demo_inbox(target_dir: Path) -> Path`: Creates a realistic messy folder under `outputs/demo_inbox` with mixed documents, images, data CSVs, archives, scripts, and a duplicate file so users can safely test and demo the automation without risking real files.
     - `organize_directory(target_dir: Path, dry_run: bool = False) -> dict[str, Any]`:
       - Maps file extensions to folders (`Documents`, `Images`, `Data`, `Code`, `Archives`, `Media`, `Other`), skipping directories, hidden/system files, and its own generated reports/manifests.
       - Computes SHA-256 hashes to flag duplicate files (moves duplicates into `Duplicates/` or tags them clearly in the report—Our Call: move exact content duplicates to `Duplicates/` after keeping the first copy in its category folder, or report & move safely with collision-free naming).
       - Handles filename collisions via `_1`, `_2` suffixing—never overwrites existing files.
       - In `dry_run=True`, plans all operations without touching disk.
       - In `dry_run=False`, moves files, writes an `automation_manifest.json` inside `target_dir` enabling full `undo_organization(manifest_path)`, and generates `automation_report.md` and `automation_log.csv`.
   - Interactive runner lets the user choose between organizing a fresh demo sandbox, entering a custom folder path (previewing dry-run before applying), or undoing a previous organization via manifest.

---

## 6. What Is Left to the Builder

- Exact CLI menu styling, table formatting, and prompt wording.
- Exact visual theme/colors for Plotly and Seaborn charts (ensure crisp readability and clean labels).
- Realistic sample dataset content in `sample_data/` (at least ~30–50 rows in `sales_sample.csv` across months/regions/categories, rich HTML snapshot in `books_sample.html` with 8–12 books, rich prose in `sample_text.txt` with punctuation/contractions/repeated words).
- Comprehensive `pytest` test suites in `tests/` covering happy paths, edge cases, invalid inputs, offline HTML parsing, chart artifact generation, dry-run/execute/undo automation, and CLI `--task` dispatch.
