"""Recommend the next book(s) to read from a shelf."""

from __future__ import annotations

import random

from shelf.models import Book


def _book_key(book: Book) -> tuple[str, str]:
    title = " ".join(book.title.split()).casefold()
    author = " ".join(book.author.split()).casefold()
    return (title, author)


def recommend_next(
    books: list[Book],
    count: int = 2,
    rng: random.Random | None = None,
) -> list[Book]:
    """Pick up to ``count`` distinct random ``to-read`` books.

    Excludes ``to-read`` entries whose normalized ``(title, author)`` already
    appears in ``done`` or ``reading`` books, deduplicates remaining ``to-read``
    copies (keeping the first), and ignores ``reading`` books.
    """
    excluded = {_book_key(book) for book in books if book.status in ("done", "reading")}
    candidates: list[Book] = []
    seen = set(excluded)
    for book in books:
        if book.status != "to-read":
            continue
        key = _book_key(book)
        if key in seen:
            continue
        seen.add(key)
        candidates.append(book)
    chooser = rng if rng is not None else random.Random()
    return chooser.sample(candidates, min(count, len(candidates)))


def print_recommendations(books: list[Book], count: int = 2) -> None:
    """Print next-book recommendations or a helpful empty-state message."""
    if not books:
        print("Your shelf is empty. Add a book with: shelf add TITLE AUTHOR")
        return
    picks = recommend_next(books, count=count)
    if not picks:
        print("No unread books to recommend. Add a book with: shelf add TITLE AUTHOR")
        return
    print("Next up:")
    for book in picks:
        print(book)
