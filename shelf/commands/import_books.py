"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from shelf.store import ShelfError, Store

REQUIRED_COLUMNS = ("title", "author")


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="import books from a CSV file")
    parser.add_argument("file", metavar="FILE", help="CSV file with title,author header")
    parser.set_defaults(handler=run)


def read_csv_rows(path: Path) -> list[tuple[str, str]]:
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if any(column not in fieldnames for column in REQUIRED_COLUMNS):
                raise ShelfError(f"{path}: expected CSV header with title,author")
            rows: list[tuple[str, str]] = []
            for row in reader:
                if None in row:
                    raise ShelfError(f"{path}:{reader.line_num}: unexpected extra columns")
                title = row.get("title")
                author = row.get("author")
                if title is None or author is None or not title.strip() or not author.strip():
                    raise ShelfError(f"{path}:{reader.line_num}: missing title or author")
                rows.append((title, author))
            return rows
    except OSError as error:
        detail = error.strerror or str(error)
        raise ShelfError(f"cannot read {path}: {detail}") from error
    except csv.Error as error:
        raise ShelfError(f"{path}: invalid CSV: {error}") from error


def run(args: argparse.Namespace, store: Store) -> int:
    rows = read_csv_rows(Path(args.file))
    seen = {(book.title, book.author) for book in store.load()}
    new_rows: list[tuple[str, str]] = []
    outcomes: list[tuple[bool, tuple[str, str]]] = []
    for entry in rows:
        if entry in seen:
            outcomes.append((False, entry))
        else:
            seen.add(entry)
            new_rows.append(entry)
            outcomes.append((True, entry))

    added = iter(store.add_many(new_rows))
    for was_added, (title, author) in outcomes:
        if was_added:
            print(f"Added {next(added)}")
        else:
            print(f"Skipped {title} by {author} (already on shelf)")
    return 0
