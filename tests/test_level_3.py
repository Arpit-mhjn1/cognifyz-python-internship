"""Tests for Level 3 Cognifyz Python Development tasks."""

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


def test_visualization_tool_categorical_only_csv(tmp_path):
    csv_file = tmp_path / "categories.csv"
    csv_file.write_text("Team,Status\nAlpha,Done\nBeta,Open\nAlpha,Done\n", encoding="utf-8")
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


def test_organize_directory_dry_run_duplicates_collisions_and_undo(tmp_path):
    inbox = level_3.prepare_demo_inbox(tmp_path / "demo_inbox")
    initial_files = sorted(p.name for p in inbox.iterdir() if p.is_file())
    assert len(initial_files) >= 7
    assert "notes.txt" in initial_files

    dry_summary = level_3.organize_directory(inbox, dry_run=True)
    assert dry_summary["dry_run"] is True
    assert dry_summary["moved_count"] >= 6
    assert dry_summary["duplicate_count"] >= 1
    assert sorted(p.name for p in inbox.iterdir() if p.is_file()) == initial_files

    run_summary = level_3.organize_directory(inbox, dry_run=False)
    assert run_summary["dry_run"] is False
    manifest_path = run_summary["manifest_path"]
    assert manifest_path.exists()
    assert run_summary["report_path"].exists()
    assert run_summary["log_csv_path"].exists()
    assert (inbox / "Duplicates").is_dir()

    collision_file = inbox / "notes.txt"
    collision_file.write_text("Brand new distinct notes content!", encoding="utf-8")
    second_run = level_3.organize_directory(inbox, dry_run=False)
    assert second_run["moved_count"] == 1
    doc_files = sorted(p.name for p in (inbox / "Documents").iterdir())
    assert "notes.txt" in doc_files and "notes_1.txt" in doc_files

    (inbox / "notes.txt").write_text("Keep me intact", encoding="utf-8")
    undo_result = level_3.undo_organization(second_run["manifest_path"])
    assert undo_result["restored_count"] >= 1
    assert (inbox / "notes.txt").read_text(encoding="utf-8") == "Keep me intact"
    assert (inbox / "notes_1.txt").read_text(encoding="utf-8") == "Brand new distinct notes content!"


def test_level_3_interactive_runners_and_cli(tmp_path):
    outputs: list[str] = []
    inputs = iter(["", str(tmp_path / "scrape_out")])
    level_3.run_task_1(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("books" in line.lower() for line in outputs)

    outputs.clear()
    inputs = iter(["", str(tmp_path / "viz_out"), "n"])
    level_3.run_task_2(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("dashboard" in line.lower() for line in outputs)
    assert (tmp_path / "viz_out" / "visualization_dashboard.html").exists()

    outputs.clear()
    demo_dir = tmp_path / "cli_demo_inbox"
    inputs = iter(["1", str(demo_dir), "n"])
    level_3.run_task_3(input_fn=lambda _: next(inputs), output_fn=outputs.append)
    assert any("report" in line.lower() or "organized" in line.lower() for line in outputs)

    assert level_3.main(["--task", "0"]) == 0


def test_organize_directory_preserves_prior_manifest_on_empty_and_second_run(tmp_path):
    inbox = level_3.prepare_demo_inbox(tmp_path / "inbox")
    run1 = level_3.organize_directory(inbox, dry_run=False)
    manifest1 = run1["manifest_path"]
    manifest1_bytes = manifest1.read_bytes()

    # Empty run must not overwrite or wipe Run 1's manifest/logs
    empty_run = level_3.organize_directory(inbox, dry_run=False)
    assert empty_run["moved_count"] == 0
    assert "manifest_path" not in empty_run
    assert manifest1.read_bytes() == manifest1_bytes

    # Non-empty second run must preserve Run 1's manifest via distinct filename
    (inbox / "extra.txt").write_text("Distinct extra file", encoding="utf-8")
    run2 = level_3.organize_directory(inbox, dry_run=False)
    manifest2 = run2["manifest_path"]
    assert manifest2 != manifest1
    assert manifest1.exists() and manifest2.exists()

    # Subsequent run must not sweep earlier timestamped artifacts into folders
    run3 = level_3.organize_directory(inbox, dry_run=False)
    assert run3["moved_count"] == 0
    assert manifest1.exists() and manifest2.exists()

    # Both batches can still be undone cleanly
    undo2 = level_3.undo_organization(manifest2)
    undo1 = level_3.undo_organization(manifest1)
    assert undo2["restored_count"] == 1
    assert undo1["restored_count"] == run1["moved_count"]


def test_organize_directory_writes_partial_manifest_on_move_error(tmp_path, monkeypatch):
    inbox = tmp_path / "partial_inbox"
    inbox.mkdir()
    (inbox / "a.txt").write_text("alpha", encoding="utf-8")
    (inbox / "b.txt").write_text("beta", encoding="utf-8")

    real_move = level_3.shutil.move
    calls = {"count": 0}

    def flaky_move(src, dst):
        calls["count"] += 1
        if calls["count"] == 2:
            raise PermissionError("Simulated locked file")
        return real_move(src, dst)

    monkeypatch.setattr(level_3.shutil, "move", flaky_move)
    with pytest.raises(PermissionError):
        level_3.organize_directory(inbox, dry_run=False)

    manifests = list(inbox.glob("automation_manifest*.json"))
    assert len(manifests) == 1
    undo_res = level_3.undo_organization(manifests[0])
    assert undo_res["restored_count"] == 1
    assert (inbox / "a.txt").read_text(encoding="utf-8") == "alpha"
    assert (inbox / "b.txt").read_text(encoding="utf-8") == "beta"


def test_fetch_html_uses_apparent_encoding_when_charset_header_missing(monkeypatch):
    raw_bytes = "<html><body><p>£51.77</p></body></html>".encode("utf-8")

    class FakeResponse:
        headers = {"content-type": "text/html"}
        encoding = "ISO-8859-1"
        apparent_encoding = "utf-8"

        @property
        def text(self):
            return raw_bytes.decode(self.encoding or "utf-8")

        def raise_for_status(self):
            return None

    monkeypatch.setattr(level_3.requests, "get", lambda *args, **kwargs: FakeResponse())
    html = level_3.fetch_html("https://example.com/books")
    assert "£51.77" in html
    assert "Â£" not in html


def test_classify_columns_keeps_multiple_date_columns_and_suppresses_warnings(tmp_path, recwarn):
    csv_file = tmp_path / "multi_date.csv"
    csv_file.write_text(
        "OrderDate,ShipDate,Runtime,Sales\n"
        "2026-01-01,2026-01-03,fast,100\n"
        "2026-01-02,2026-01-05,slow,150\n",
        encoding="utf-8",
    )
    df = level_3.load_dataset(csv_file)
    numeric_cols, categorical_cols, date_col = level_3._classify_columns(df)
    assert numeric_cols == ["Sales"]
    assert date_col == "OrderDate"
    assert "ShipDate" in categorical_cols
    assert "Runtime" in categorical_cols
    assert len(recwarn) == 0
