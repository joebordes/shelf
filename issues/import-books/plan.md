# Plan: `shelf import FILE`

Add a `python3 -m shelf import FILE` command to import books from a CSV file with a `title,author` header.

## Duplicate-Handling Decision

**Chosen option:** Skip exact `(title, author)` duplicates and report them.

- Keeps imports idempotent and safe to re-run.
- Preserves existing books' `id`, `status` (`to-read`, `reading`, `done`), `added_at`, and `finished_at`.
- Handles repeated rows within the same CSV (such as `books.csv`) as well as books already saved on the shelf.

## Tasks

### Task 1: Read the CSV header (`title,author`) and import new books — Done (`b15533e`)

- [x] Register `shelf import FILE` in `shelf/commands/import_books.py` (named `import_books.py` to avoid Python's `import` keyword, matching `list_books.py`).
- [x] Parse `FILE` using `csv.DictReader` (`encoding="utf-8"`, `newline=""`) so quoted commas (e.g. `"I, Robot"`) are handled properly.
- [x] Raise `ShelfError` (exit code `1`) on unreadable files, missing `title`/`author` header columns, extra columns, or rows with missing/blank `title` or `author`, validating all rows before writing.
- [x] Add `Store.add_many()` in `shelf/store.py` for atomic batch writes with sequential IDs and default `"to-read"` status.
- [x] Print `Added <book>` for each imported book.
- [x] Add unit and CLI tests in `tests/test_store.py` and `tests/test_cli.py`.

### Task 2: Handle rows whose exact `title` and `author` are already on the shelf — Pending

- [ ] Track exact `(title, author)` pairs seeded from `store.load()` and updated as new rows are accepted during an import.
- [ ] Skip any row whose `(title, author)` is already present (either on the existing shelf or from an earlier row in the same CSV), leaving the existing book untouched and not allocating a new ID.
- [ ] Print `Skipped <title> by <author> (already on shelf)` for each duplicate row while keeping `Added <book>` output for new books.
- [ ] Add unit and CLI tests in `tests/test_store.py` and `tests/test_cli.py` covering:
  - Duplicates against existing shelf books (verifying `id` and `reading`/`done` progress stay intact).
  - Duplicate rows within the same CSV file.
  - Re-running `shelf import` on an already-imported CSV (exiting `0` with all rows skipped).
