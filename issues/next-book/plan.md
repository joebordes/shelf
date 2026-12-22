# next-book

## 1. My rule

Recommend up to **two** distinct unread books at random from `to-read` entries, exposed both as a new `shelf next` command and via `shelf finish ID --next`.

### Selection & filtering (`shelf/recommend.py`)
- Add `recommend_next(books: list[Book], count: int = 2, rng: random.Random | None = None) -> list[Book]`.
- Normalize identity as `(title, author)` with whitespace collapsed/trimmed and case-folded.
- Exclude any `to-read` book whose normalized `(title, author)` matches a `done` or `reading` book.
- Deduplicate remaining `to-read` entries by normalized `(title, author)` (keeping the first entry) so the two picks are always distinct books.
- Ignore `reading` books completely (neither recommended nor mentioned).
- Return `min(count, len(candidates))` books chosen randomly with `random.Random.sample`.
- Keep the `Book` schema and `books.json` format unchanged.

### CLI surface
- **New command `shelf next`** (`shelf/commands/next_book.py`, auto-discovered via `shelf/commands/__init__.py`):
  - Loads books from `store` and calls `recommend_next(books, count=2)`.
  - Empty shelf: print `Your shelf is empty. Add a book with: shelf add TITLE AUTHOR` and exit `0`.
  - No eligible `to-read` candidates: print `No unread books to recommend. Add a book with: shelf add TITLE AUTHOR` and exit `0`.
  - 1–2 candidates: print `Next up:` followed by one line per book using `str(book)`, and exit `0`.
- **Flag `shelf finish ID --next`** (`shelf/commands/progress.py`):
  - Add `--next` (`action="store_true"`) only to `finish` (not `start`).
  - Without `--next`, `shelf finish ID` behaves and prints identically to today.
  - With `--next`, after moving the book to `done`, reload the shelf and print the same `Next up:` recommendation block (or the no-unread-books message), so the just-finished book and any duplicate `to-read` copy of it are excluded.

### Verification
- Unit tests for `recommend_next`: duplicate exclusion against `done`/`reading`, case/whitespace normalization, deduping duplicate `to-read` copies, ignoring `reading`, returning 0/1/2 books, and testing against `issues/next-book/reader-shelf.json`.
- CLI tests in `tests/test_cli.py`: `shelf next` (empty, none eligible, 1 eligible, ≥2 eligible), `shelf finish ID --next`, and plain `shelf finish ID` staying unchanged.
- Run `python3 -m unittest`.

## 2. The alternative I rejected

- **Ranking strategies other than random**: FIFO (`added_at`, `id`), LIFO, same-author affinity, and alphabetical ordering.
- **Schema changes**: adding `priority`, `tags`/`genre`, `pages`, or `rating` fields (breaks the current exact-key contract on `Book.to_dict()`).
- **Single-book recommendation** or adding a configurable `--count` flag.
- **Surfacing `reading` books** (either recommending them first or printing a reminder).
- **Keeping duplicates** in the candidate pool.
- **Unconditional output on `shelf finish ID`** (breaks the existing exact stdout test in `tests/test_cli.py`).
- **Flag on `shelf list --next`** instead of a dedicated `shelf next` command.

## 3. What it should answer (written before building)

- **Empty shelf** (`shelf next`): exits `0`, prints `Your shelf is empty. Add a book with: shelf add TITLE AUTHOR`.
- **No eligible books left** (all `done`, `reading`, or duplicates of `done`/`reading`): exits `0`, prints `No unread books to recommend. Add a book with: shelf add TITLE AUTHOR`.
- **1 eligible book**: exits `0`, prints `Next up:` followed by that 1 book.
- **2 or more eligible books**: exits `0`, prints `Next up:` followed by 2 distinct random books.
- **`shelf finish ID` (without `--next`)**: unchanged (`Finished #<id> [done] <title> by <author>`).
- **`shelf finish ID --next`**: prints `Finished ...` followed by `Next up:` with up to 2 recommendations that exclude the just-finished book and any duplicate `to-read` copy of it (or the no-unread-books message).
- **On `issues/next-book/reader-shelf.json`**: picks **2 distinct books** randomly from the 5 eligible candidates:
  - `#6` *I, Robot* — Isaac Asimov
  - `#7` *A Psalm for the Wild-Built* — Becky Chambers
  - `#9` *The Fifth Season* — N. K. Jemisin
  - `#10` *Project Hail Mary* — Andy Weir
  - `#12` *Babel* — R. F. Kuang
  - Never recommends `#2` *Kindred* (`reading`), `#5` *A Wizard of Earthsea* (duplicate of `done` `#3`), or `#8` *Piranesi* (duplicate of `done` `#4`).

## 4. What came out

