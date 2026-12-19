"""Cognifyz Python Development Internship — Level 3 (Tasks 1 to 3).

Tasks included:
1. Web Scraper (BeautifulSoup + requests with offline HTML fallback)
2. Interactive Data Visualization Tool (Plotly interactive HTML + Seaborn/Matplotlib PNG)
3. Task Automation (Safe directory organizer, duplicate isolator, audit report & undo)
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from typing import TYPE_CHECKING, Any, Callable
from urllib.parse import urljoin
import warnings
import webbrowser

from bs4 import BeautifulSoup, FeatureNotFound
import requests

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

if TYPE_CHECKING:
    import pandas as pd
    import plotly.graph_objects as go


def _get_pandas():
    import pandas as pd

    return pd


def _get_plotly():
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    return go, make_subplots


def _get_matplotlib_seaborn():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    return plt, sns

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_SAMPLE_HTML = BASE_DIR / "sample_data" / "books_sample.html"
DEFAULT_SAMPLE_CSV = BASE_DIR / "sample_data" / "sales_sample.csv"
DEFAULT_OUTPUT_DIR = BASE_DIR / "outputs"

_RATING_MAP = {
    "One": "1/5",
    "Two": "2/5",
    "Three": "3/5",
    "Four": "4/5",
    "Five": "5/5",
}


def _make_soup(html: str) -> BeautifulSoup:
    """Create a BeautifulSoup document preferring lxml and falling back to html.parser."""
    try:
        return BeautifulSoup(html, "lxml")
    except FeatureNotFound:
        return BeautifulSoup(html, "html.parser")


def fetch_html(source: str, timeout: int = 10) -> str:
    """Fetch HTML content from an HTTP(S) URL or a local HTML file path."""
    cleaned = source.strip()
    if cleaned.lower().startswith(("http://", "https://")):
        response = requests.get(
            cleaned,
            headers={"User-Agent": "CognifyzPythonInternScraper/1.0"},
            timeout=timeout,
        )
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()
        if "charset=" not in content_type:
            response.encoding = response.apparent_encoding or "utf-8"
        elif not response.encoding:
            response.encoding = "utf-8"
        return response.text

    path = Path(cleaned)
    if not path.is_file():
        raise FileNotFoundError(f"HTML file not found: {path}")
    return path.read_text(encoding="utf-8")


def scrape_books(html: str, base_url: str = "") -> list[dict[str, Any]]:
    """Extract book catalog records from product_pod HTML elements."""
    soup = _make_soup(html)
    records: list[dict[str, Any]] = []

    for pod in soup.select("article.product_pod"):
        anchor = pod.select_one("h3 a")
        title = ""
        link = ""
        if anchor is not None:
            title = str(anchor.get("title") or anchor.get_text(strip=True)).strip()
            href = str(anchor.get("href") or "").strip()
            link = urljoin(base_url, href) if base_url and href else href

        price_el = pod.select_one("p.price_color")
        price = price_el.get_text(strip=True) if price_el is not None else ""

        avail_el = pod.select_one("p.instock.availability")
        availability = (
            " ".join(avail_el.get_text().split()) if avail_el is not None else "Unknown"
        )

        rating = "Unrated"
        rating_el = pod.select_one("p.star-rating")
        if rating_el is not None:
            for cls in rating_el.get("class", []):
                if cls in _RATING_MAP:
                    rating = _RATING_MAP[cls]
                    break

        records.append(
            {
                "title": title,
                "price": price,
                "rating": rating,
                "availability": availability,
                "link": link,
            }
        )
    return records


def scrape_generic_page(html: str, url: str = "") -> dict[str, Any]:
    """Extract title, headings, hyperlinks, and paragraph count from arbitrary HTML."""
    soup = _make_soup(html)
    title = soup.title.get_text(strip=True) if soup.title else ""

    headings = [
        {"level": tag.name, "text": " ".join(tag.get_text().split())}
        for tag in soup.find_all(["h1", "h2", "h3"])
        if tag.get_text(strip=True)
    ]

    links: list[dict[str, str]] = []
    for anchor in soup.find_all("a", href=True):
        href = str(anchor["href"]).strip()
        resolved = urljoin(url, href) if url else href
        links.append({"text": " ".join(anchor.get_text().split()), "href": resolved})

    return {
        "url": url,
        "title": title,
        "headings": headings,
        "links": links,
        "paragraph_count": len(soup.find_all("p")),
    }


def scrape_target(
    source: str = str(DEFAULT_SAMPLE_HTML),
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    timeout: int = 10,
) -> dict[str, Any]:
    """Scrape a URL or local HTML file and export structured JSON/CSV outputs."""
    html = fetch_html(source, timeout=timeout)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    is_url = source.strip().lower().startswith(("http://", "https://"))
    base_url = source.strip() if is_url else ""

    books = scrape_books(html, base_url=base_url)
    if books:
        json_path = out_dir / "scraped_books.json"
        csv_path = out_dir / "scraped_books.csv"
        json_path.write_text(json.dumps(books, indent=2, ensure_ascii=False), encoding="utf-8")

        fieldnames = ["title", "price", "rating", "availability", "link"]
        with csv_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(books)

        return {
            "mode": "books",
            "source": source,
            "records": books,
            "json_path": json_path,
            "csv_path": csv_path,
        }

    data = scrape_generic_page(html, url=base_url)
    json_path = out_dir / "scraped_page.json"
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "mode": "generic",
        "source": source,
        "data": data,
        "json_path": json_path,
    }


def _classify_columns(df: pd.DataFrame) -> tuple[list[str], list[str], str | None]:
    """Identify numeric columns, categorical columns, and optional date column."""
    pd = _get_pandas()
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    date_col: str | None = None
    categorical_cols: list[str] = []

    for col in df.columns:
        if col in numeric_cols:
            continue
        if date_col is None and ("date" in col.lower() or "time" in col.lower()):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().sum() >= max(1, len(df) // 2):
                date_col = col
                continue
        categorical_cols.append(col)

    return numeric_cols, categorical_cols, date_col


def load_dataset(csv_path: str | Path) -> pd.DataFrame:
    """Load and validate a non-empty CSV dataset into a DataFrame."""
    pd = _get_pandas()
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset CSV not found: {path}")
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"Dataset CSV contains no rows: {path}")
    return df


def build_interactive_dashboard(
    df: pd.DataFrame,
    output_html: str | Path,
    title: str = "Dataset Interactive Dashboard",
) -> Path:
    """Generate a 2x2 interactive Plotly HTML dashboard adapting to CSV columns."""
    go, make_subplots = _get_plotly()
    out_path = Path(output_html)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    numeric_cols, categorical_cols, date_col = _classify_columns(df)
    subplot_titles = _dashboard_titles(numeric_cols, categorical_cols, date_col)
    specs = (
        None
        if numeric_cols
        else [[{"type": "xy"}, {"type": "xy"}], [{"type": "domain"}, {"type": "xy"}]]
    )
    fig = make_subplots(rows=2, cols=2, subplot_titles=subplot_titles, specs=specs)

    if numeric_cols:
        primary = numeric_cols[0]
        _add_trend_trace(fig, df, primary, date_col, categorical_cols)
        _add_category_or_top_bar(fig, df, primary, categorical_cols)
        _add_relationship_trace(fig, df, numeric_cols, categorical_cols)
        _add_distribution_or_corr_trace(fig, df, numeric_cols)
    else:
        col_a = categorical_cols[0] if categorical_cols else df.columns[0]
        col_b = categorical_cols[1] if len(categorical_cols) > 1 else col_a
        counts_a = df[col_a].fillna("Missing").astype(str).value_counts().head(10)
        counts_b = df[col_b].fillna("Missing").astype(str).value_counts().head(10)
        non_null = df.notna().sum()

        fig.add_trace(
            go.Bar(x=counts_a.index.tolist(), y=counts_a.values.tolist(), name=col_a),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Bar(x=counts_b.index.tolist(), y=counts_b.values.tolist(), name=col_b),
            row=1,
            col=2,
        )
        fig.add_trace(
            go.Pie(labels=counts_a.index.tolist(), values=counts_a.values.tolist(), name=col_a),
            row=2,
            col=1,
        )
        fig.add_trace(
            go.Bar(x=non_null.index.tolist(), y=non_null.values.tolist(), name="Non-Null"),
            row=2,
            col=2,
        )

    fig.update_layout(
        title_text=title,
        template="plotly_white",
        height=820,
        showlegend=True,
    )
    fig.write_html(str(out_path), include_plotlyjs="cdn")
    return out_path


def _dashboard_titles(
    numeric_cols: list[str],
    categorical_cols: list[str],
    date_col: str | None,
) -> tuple[str, str, str, str]:
    if not numeric_cols:
        return (
            "Primary Category Counts",
            "Secondary Category Counts",
            "Column Availability",
            "Non-Null Row Counts",
        )
    primary = numeric_cols[0]
    t1 = f"{primary} Over {date_col or 'Row Index'}"
    t2 = f"{primary} by {categorical_cols[0]}" if categorical_cols else f"Top {primary} Values"
    t3 = (
        f"{numeric_cols[0]} vs {numeric_cols[1]}"
        if len(numeric_cols) >= 2
        else f"{primary} Box Spread"
    )
    t4 = "Numeric Correlation Matrix" if len(numeric_cols) >= 2 else f"{primary} Distribution"
    return (t1, t2, t3, t4)


def _add_trend_trace(
    fig: go.Figure,
    df: pd.DataFrame,
    primary: str,
    date_col: str | None,
    categorical_cols: list[str],
) -> None:
    pd = _get_pandas()
    go, _ = _get_plotly()
    if date_col:
        work = df[[date_col, primary]].copy()
        work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
        work = work.dropna(subset=[date_col, primary]).groupby(date_col, as_index=False)[primary].sum()
        work = work.sort_values(date_col)
        x_vals = work[date_col].dt.strftime("%Y-%m-%d").tolist()
        y_vals = work[primary].tolist()
    else:
        clean = df[primary].dropna()
        x_vals = list(range(len(clean)))
        y_vals = clean.tolist()

    fig.add_trace(
        go.Scatter(x=x_vals, y=y_vals, mode="lines+markers", name=f"{primary} Trend"),
        row=1,
        col=1,
    )


def _add_category_or_top_bar(
    fig: go.Figure,
    df: pd.DataFrame,
    primary: str,
    categorical_cols: list[str],
) -> None:
    go, _ = _get_plotly()
    if categorical_cols:
        cat = categorical_cols[0]
        grouped = (
            df.groupby(cat, dropna=False)[primary]
            .sum(min_count=1)
            .fillna(0)
            .sort_values(ascending=False)
            .head(10)
        )
        fig.add_trace(
            go.Bar(x=[str(k) for k in grouped.index], y=grouped.values.tolist(), name=f"By {cat}"),
            row=1,
            col=2,
        )
    else:
        clean = df[primary].dropna().head(15)
        fig.add_trace(
            go.Bar(x=[f"Row {i}" for i in clean.index], y=clean.tolist(), name=primary),
            row=1,
            col=2,
        )


def _add_relationship_trace(
    fig: go.Figure,
    df: pd.DataFrame,
    numeric_cols: list[str],
    categorical_cols: list[str],
) -> None:
    go, _ = _get_plotly()
    if len(numeric_cols) >= 2:
        x_col, y_col = numeric_cols[0], numeric_cols[1]
        pair = df[[x_col, y_col]].dropna()
        hover = df.loc[pair.index, categorical_cols[0]].astype(str) if categorical_cols else None
        fig.add_trace(
            go.Scatter(
                x=pair[x_col].tolist(),
                y=pair[y_col].tolist(),
                mode="markers",
                text=hover.tolist() if hover is not None else None,
                name=f"{x_col} vs {y_col}",
            ),
            row=2,
            col=1,
        )
    else:
        col = numeric_cols[0]
        fig.add_trace(
            go.Box(y=df[col].dropna().tolist(), name=col),
            row=2,
            col=1,
        )


def _add_distribution_or_corr_trace(
    fig: go.Figure,
    df: pd.DataFrame,
    numeric_cols: list[str],
) -> None:
    go, _ = _get_plotly()
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr(numeric_only=True).fillna(0.0)
        fig.add_trace(
            go.Heatmap(
                z=corr.values.tolist(),
                x=corr.columns.tolist(),
                y=corr.index.tolist(),
                colorscale="Blues",
                zmin=-1,
                zmax=1,
                name="Correlation",
            ),
            row=2,
            col=2,
        )
    else:
        col = numeric_cols[0]
        fig.add_trace(
            go.Histogram(x=df[col].dropna().tolist(), name=f"{col} Hist"),
            row=2,
            col=2,
        )


def build_static_summary(
    df: pd.DataFrame,
    output_png: str | Path,
    title: str = "Dataset Summary Charts",
) -> Path:
    """Generate a high-DPI Seaborn/Matplotlib summary PNG from any CSV DataFrame."""
    plt, sns = _get_matplotlib_seaborn()
    out_path = Path(output_png)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    numeric_cols, categorical_cols, _ = _classify_columns(df)
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    try:
        if numeric_cols and categorical_cols:
            cat = categorical_cols[0]
            primary = numeric_cols[0]
            grouped = (
                df.groupby(cat, dropna=False)[primary]
                .sum(min_count=1)
                .fillna(0)
                .sort_values(ascending=False)
                .head(8)
                .reset_index()
            )
            grouped[cat] = grouped[cat].astype(str)
            sns.barplot(data=grouped, x=cat, y=primary, ax=axes[0], color="#2B6CB0")
            axes[0].set_title(f"{primary} by {cat}")
            axes[0].tick_params(axis="x", rotation=25)
        elif numeric_cols:
            primary = numeric_cols[0]
            sns.histplot(df[primary].dropna(), kde=False, ax=axes[0], color="#2B6CB0")
            axes[0].set_title(f"{primary} Distribution")
        else:
            col = categorical_cols[0] if categorical_cols else df.columns[0]
            counts = df[col].fillna("Missing").astype(str).value_counts().head(8)
            sns.barplot(x=counts.index.tolist(), y=counts.values.tolist(), ax=axes[0], color="#2B6CB0")
            axes[0].set_title(f"{col} Counts")
            axes[0].tick_params(axis="x", rotation=25)

        if len(numeric_cols) >= 2:
            corr = df[numeric_cols].corr(numeric_only=True).fillna(0.0)
            sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", ax=axes[1])
            axes[1].set_title("Numeric Correlation Heatmap")
        elif len(numeric_cols) == 1:
            primary = numeric_cols[0]
            axes[1].boxplot(
                df[primary].dropna().tolist(),
                orientation="vertical",
                patch_artist=True,
                boxprops={"facecolor": "#63B3ED"},
            )
            axes[1].set_title(f"{primary} Spread")
        else:
            non_null = df.notna().sum()
            sns.barplot(
                x=non_null.index.tolist(),
                y=non_null.values.tolist(),
                ax=axes[1],
                color="#48BB78",
            )
            axes[1].set_title("Non-Null Count per Column")
            axes[1].tick_params(axis="x", rotation=25)

        fig.suptitle(title, fontsize=14, fontweight="bold")
        fig.tight_layout()
        fig.savefig(str(out_path), dpi=150)
    finally:
        plt.close(fig)

    return out_path


def run_visualization_tool(
    csv_path: str | Path = DEFAULT_SAMPLE_CSV,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    open_browser: bool = False,
) -> dict[str, Path]:
    """Load a CSV dataset and build both interactive Plotly HTML and Seaborn PNG."""
    df = load_dataset(csv_path)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = Path(csv_path).stem

    html_path = build_interactive_dashboard(
        df,
        out_dir / "visualization_dashboard.html",
        title=f"Interactive Dashboard — {name}",
    )
    png_path = build_static_summary(
        df,
        out_dir / "visualization_summary.png",
        title=f"Summary Charts — {name}",
    )
    if open_browser:
        webbrowser.open(html_path.resolve().as_uri())

    return {"html": html_path, "png": png_path}


_CATEGORY_EXTENSIONS: dict[str, set[str]] = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt"},
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"},
    "Data": {".csv", ".tsv", ".json", ".xlsx", ".xls", ".parquet", ".xml"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".sql", ".sh", ".ps1"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Media": {".mp3", ".wav", ".mp4", ".mov", ".avi", ".mkv"},
}
_CATEGORY_FOLDERS = set(_CATEGORY_EXTENSIONS.keys()) | {"Other", "Duplicates"}


def _is_automation_artifact(filename: str) -> bool:
    return (
        (filename.startswith("automation_manifest") and filename.endswith(".json"))
        or (filename.startswith("automation_log") and filename.endswith(".csv"))
        or (filename.startswith("automation_report") and filename.endswith(".md"))
    )


def _write_automation_artifacts(
    root: Path,
    completed_moves: list[dict[str, Any]],
) -> tuple[Path, Path, Path]:
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%S_%fZ")
    timestamp = now.isoformat()

    manifest_path = _unique_destination(root, f"automation_manifest_{stamp}.json")
    log_csv_path = _unique_destination(root, f"automation_log_{stamp}.csv")
    report_path = _unique_destination(root, f"automation_report_{stamp}.md")

    manifest_payload = {
        "created_at": timestamp,
        "target_dir": str(root),
        "moves": [
            {"from": m["from"], "to": m["to"], "category": m["category"]}
            for m in completed_moves
        ],
    }
    manifest_path.write_text(json.dumps(manifest_payload, indent=2), encoding="utf-8")

    fieldnames = [
        "filename",
        "from",
        "to",
        "category",
        "size_bytes",
        "duplicate",
        "sha256",
    ]
    with log_csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(completed_moves)

    actual_cats: dict[str, int] = {}
    actual_dups = 0
    for move in completed_moves:
        actual_cats[move["category"]] = actual_cats.get(move["category"], 0) + 1
        if move["duplicate"]:
            actual_dups += 1

    report_lines = [
        "# Directory Automation Audit Report",
        "",
        f"- **Target Directory:** `{root}`",
        f"- **Generated (UTC):** {timestamp}",
        f"- **Files Organized:** {len(completed_moves)}",
        f"- **Duplicates Isolated:** {actual_dups}",
        "",
        "## Category Breakdown",
        "",
    ]
    for cat, count in sorted(actual_cats.items()):
        report_lines.append(f"- **{cat}:** {count}")
    report_lines.extend(["", "## Move Log", ""])
    for move in completed_moves:
        dup_tag = " *(duplicate)*" if move["duplicate"] else ""
        report_lines.append(
            f"- `{move['filename']}` -> `{Path(move['to']).relative_to(root)}`{dup_tag}"
        )
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    return manifest_path, log_csv_path, report_path


def _classify_extension(suffix: str) -> str:
    ext = suffix.lower()
    for category, extensions in _CATEGORY_EXTENSIONS.items():
        if ext in extensions:
            return category
    return "Other"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_destination(
    dest_dir: Path,
    filename: str,
    reserved: set[Path] | None = None,
) -> Path:
    candidate = dest_dir / filename
    taken = reserved if reserved is not None else set()
    if not candidate.exists() and candidate not in taken:
        return candidate

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        alt = dest_dir / f"{stem}_{counter}{suffix}"
        if not alt.exists() and alt not in taken:
            return alt
        counter += 1


def prepare_demo_inbox(target_dir: str | Path) -> Path:
    """Create a realistic cluttered sandbox folder for demonstrating Task 3 automation."""
    inbox = Path(target_dir)
    inbox.mkdir(parents=True, exist_ok=True)

    notes_content = "Cognifyz Python internship notes and action items.\n"
    sample_files: dict[str, bytes | str] = {
        "notes.txt": notes_content,
        "notes_copy.txt": notes_content,
        "summary.docx": b"PK\x03\x04Demo Word document placeholder",
        "banner.png": b"\x89PNG\r\n\x1a\nDemo PNG placeholder",
        "metrics.csv": "Metric,Value\nAccuracy,0.96\nRecall,0.94\n",
        "script.py": "print('Hello from Cognifyz automation demo!')\n",
        "backup.zip": b"PK\x05\x06Demo archive placeholder",
        "misc.bin": b"\x00\x01\x02Demo binary artifact",
    }

    for name, content in sample_files.items():
        path = inbox / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")

    return inbox


def organize_directory(
    target_dir: str | Path,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Organize root-level files by category, isolate duplicates, and emit reports."""
    root = Path(target_dir)
    if not root.exists():
        raise FileNotFoundError(f"Target directory not found: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Target path is not a directory: {root}")

    seen_hashes: dict[str, str] = {}
    for folder_name in _CATEGORY_FOLDERS - {"Duplicates"}:
        subdir = root / folder_name
        if subdir.is_dir():
            for existing in sorted(subdir.iterdir()):
                if existing.is_file():
                    seen_hashes.setdefault(_sha256_file(existing), str(existing))

    reserved_paths: set[Path] = set()
    planned_moves: list[dict[str, Any]] = []
    category_counts: dict[str, int] = {}
    duplicate_count = 0

    for entry in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_file():
            continue
        if entry.name.startswith(".") or _is_automation_artifact(entry.name):
            continue

        file_hash = _sha256_file(entry)
        is_duplicate = file_hash in seen_hashes
        if is_duplicate:
            category = "Duplicates"
            duplicate_count += 1
        else:
            seen_hashes[file_hash] = str(entry)
            category = _classify_extension(entry.suffix)

        dest_dir = root / category
        dest_path = _unique_destination(dest_dir, entry.name, reserved=reserved_paths)
        reserved_paths.add(dest_path)

        category_counts[category] = category_counts.get(category, 0) + 1
        planned_moves.append(
            {
                "filename": entry.name,
                "from": str(entry),
                "to": str(dest_path),
                "category": category,
                "size_bytes": entry.stat().st_size,
                "duplicate": is_duplicate,
                "sha256": file_hash,
            }
        )

    summary: dict[str, Any] = {
        "dry_run": dry_run,
        "target_dir": root,
        "moved_count": len(planned_moves),
        "duplicate_count": duplicate_count,
        "categories": category_counts,
        "planned_moves": planned_moves,
    }

    if dry_run or not planned_moves:
        return summary

    completed_moves: list[dict[str, Any]] = []
    try:
        for move in planned_moves:
            src = Path(move["from"])
            dst = Path(move["to"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            completed_moves.append(move)
    finally:
        if completed_moves:
            manifest_path, log_csv_path, report_path = _write_automation_artifacts(
                root, completed_moves
            )
            summary["manifest_path"] = manifest_path
            summary["log_csv_path"] = log_csv_path
            summary["report_path"] = report_path

    return summary


def undo_organization(manifest_path: str | Path) -> dict[str, Any]:
    """Restore organized files safely from automation_manifest.json without overwriting."""
    manifest_file = Path(manifest_path)
    if not manifest_file.is_file():
        raise FileNotFoundError(f"Manifest file not found: {manifest_file}")

    payload = json.loads(manifest_file.read_text(encoding="utf-8"))
    moves = payload.get("moves", [])
    restored_count = 0
    skipped_count = 0
    touched_dirs: set[Path] = set()

    for entry in reversed(moves):
        current = Path(entry["to"])
        original = Path(entry["from"])
        if not current.is_file():
            skipped_count += 1
            continue

        touched_dirs.add(current.parent)
        original.parent.mkdir(parents=True, exist_ok=True)
        restore_dest = _unique_destination(original.parent, original.name)
        shutil.move(str(current), str(restore_dest))
        restored_count += 1

    for folder in touched_dirs:
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()

    manifest_file.unlink()
    return {
        "restored_count": restored_count,
        "skipped_count": skipped_count,
    }


def run_task_1(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Level 3 Task 1: Web Scraper."""
    source = input_fn(
        f"Enter URL or HTML path (press Enter for sample {DEFAULT_SAMPLE_HTML.name}): "
    ).strip()
    if not source:
        source = str(DEFAULT_SAMPLE_HTML)

    out_raw = input_fn(
        f"Enter output folder (press Enter for {DEFAULT_OUTPUT_DIR.name}): "
    ).strip()
    output_dir = Path(out_raw) if out_raw else DEFAULT_OUTPUT_DIR

    try:
        result = scrape_target(source=source, output_dir=output_dir)
    except (FileNotFoundError, OSError, requests.RequestException) as exc:
        output_fn(f"Scraper error: {exc}")
        return

    if result["mode"] == "books":
        output_fn(f"Scraped {len(result['records'])} book record(s).")
        output_fn(f"Saved JSON: {result['json_path']}")
        output_fn(f"Saved CSV:  {result['csv_path']}")
    else:
        data = result["data"]
        output_fn(
            f"Scraped page '{data['title'] or source}': "
            f"{len(data['headings'])} headings, {len(data['links'])} links."
        )
        output_fn(f"Saved JSON: {result['json_path']}")


def run_task_2(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Level 3 Task 2: Data Visualization Tool."""
    csv_raw = input_fn(
        f"Enter CSV path (press Enter for sample {DEFAULT_SAMPLE_CSV.name}): "
    ).strip()
    csv_path = Path(csv_raw) if csv_raw else DEFAULT_SAMPLE_CSV

    out_raw = input_fn(
        f"Enter output folder (press Enter for {DEFAULT_OUTPUT_DIR.name}): "
    ).strip()
    output_dir = Path(out_raw) if out_raw else DEFAULT_OUTPUT_DIR

    open_choice = input_fn("Open interactive dashboard in browser? (y/N): ").strip().lower()
    open_browser = open_choice in {"y", "yes"}

    try:
        outputs = run_visualization_tool(
            csv_path=csv_path,
            output_dir=output_dir,
            open_browser=open_browser,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        output_fn(f"Visualization error: {exc}")
        return

    output_fn(f"Interactive Plotly dashboard: {outputs['html']}")
    output_fn(f"Static Seaborn/Matplotlib PNG: {outputs['png']}")


def run_task_3(input_fn: InputFn = input, output_fn: OutputFn = print) -> None:
    """Interactive runner for Level 3 Task 3: File Organizer & Audit Report Automation."""
    output_fn("Automation modes:")
    output_fn("  1. Create & organize a safe demo inbox")
    output_fn("  2. Organize an existing folder (with dry-run preview)")
    output_fn("  3. Undo a previous organization using automation_manifest.json")
    mode = input_fn("Choose mode (1-3): ").strip()

    try:
        if mode == "1":
            raw_dir = input_fn(
                f"Demo folder path (press Enter for {DEFAULT_OUTPUT_DIR / 'demo_inbox'}): "
            ).strip()
            inbox = prepare_demo_inbox(raw_dir or (DEFAULT_OUTPUT_DIR / "demo_inbox"))
            dry_ans = input_fn("Dry-run preview only? (y/N): ").strip().lower()
            summary = organize_directory(inbox, dry_run=dry_ans in {"y", "yes"})
            output_fn(
                f"Demo inbox {'previewed' if summary['dry_run'] else 'organized'}: "
                f"{summary['moved_count']} file(s), {summary['duplicate_count']} duplicate(s)."
            )
            if not summary["dry_run"]:
                output_fn(f"Report:   {summary['report_path']}")
                output_fn(f"CSV log:  {summary['log_csv_path']}")
                output_fn(f"Manifest: {summary['manifest_path']}")
        elif mode == "2":
            raw_dir = input_fn("Enter folder path to organize: ").strip()
            if not raw_dir:
                output_fn("Cancelled: no folder path provided.")
                return
            preview = organize_directory(raw_dir, dry_run=True)
            output_fn(
                f"Dry-run preview: {preview['moved_count']} file(s) would move, "
                f"{preview['duplicate_count']} duplicate(s) detected."
            )
            if preview["moved_count"] == 0:
                return
            confirm = input_fn("Apply these moves? (y/N): ").strip().lower()
            if confirm in {"y", "yes"}:
                applied = organize_directory(raw_dir, dry_run=False)
                output_fn(f"Organized {applied['moved_count']} file(s). Report: {applied['report_path']}")
            else:
                output_fn("Cancelled; no files were moved.")
        elif mode == "3":
            manifest_raw = input_fn("Enter path to automation_manifest.json: ").strip()
            result = undo_organization(manifest_raw)
            output_fn(
                f"Undo complete: restored {result['restored_count']} file(s), "
                f"skipped {result['skipped_count']} missing file(s)."
            )
        else:
            output_fn("Invalid mode choice. Enter 1, 2, or 3.")
    except (FileNotFoundError, NotADirectoryError, OSError, json.JSONDecodeError) as exc:
        output_fn(f"Automation error: {exc}")


_TASK_RUNNERS: dict[int, tuple[str, Callable[[InputFn, OutputFn], None]]] = {
    1: ("Web Scraper (BeautifulSoup)", run_task_1),
    2: ("Interactive Data Visualization Tool", run_task_2),
    3: ("Task Automation (File Organizer & Report)", run_task_3),
}


def main(argv: list[str] | None = None) -> int:
    """Run Level 3 tasks via CLI flag or interactive menu."""
    parser = argparse.ArgumentParser(description="Cognifyz Python Internship — Level 3")
    parser.add_argument(
        "--task",
        type=int,
        choices=[0, 1, 2, 3],
        help="Run a specific task (1-3) directly, or 0 to exit immediately.",
    )
    args = parser.parse_args(argv)

    if args.task == 0:
        return 0
    if args.task is not None:
        _, runner = _TASK_RUNNERS[args.task]
        runner(input, print)
        return 0

    while True:
        print("\n=== Level 3 Menu ===")
        for num, (title, _) in _TASK_RUNNERS.items():
            print(f"  {num}. {title}")
        print("  0. Exit")
        choice = input("Select a task (0-3): ").strip()
        if choice == "0":
            print("Exiting Level 3.")
            return 0
        if choice.isdigit() and int(choice) in _TASK_RUNNERS:
            title, runner = _TASK_RUNNERS[int(choice)]
            print(f"\n--- {title} ---")
            runner(input, print)
        else:
            print("Invalid choice. Please enter a number from 0 to 3.")


if __name__ == "__main__":
    raise SystemExit(main())
