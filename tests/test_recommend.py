import json
import random
import unittest
from pathlib import Path

from shelf.models import Book
from shelf.recommend import recommend_next

READER_SHELF = Path(__file__).resolve().parents[1] / "issues" / "next-book" / "reader-shelf.json"


class RecommendNextTest(unittest.TestCase):
    def test_empty_shelf_returns_no_candidates(self):
        self.assertEqual(recommend_next([]), [])

    def test_ignores_reading_and_done_books(self):
        books = [
            Book(id=1, title="Dune", author="Frank Herbert", status="done"),
            Book(id=2, title="Kindred", author="Octavia E. Butler", status="reading"),
        ]

        self.assertEqual(recommend_next(books), [])

    def test_excludes_to_read_duplicates_of_done_and_reading_books(self):
        books = [
            Book(id=1, title="Dune", author="Frank Herbert", status="done"),
            Book(id=2, title="Kindred", author="Octavia E. Butler", status="reading"),
            Book(id=3, title="  dune ", author="frank   herbert", status="to-read"),
            Book(id=4, title="KINDRED", author="octavia e. butler", status="to-read"),
            Book(id=5, title="I, Robot", author="Isaac Asimov", status="to-read"),
        ]

        result = recommend_next(books, count=2, rng=random.Random(0))

        self.assertEqual([b.id for b in result], [5])

    def test_deduplicates_multiple_to_read_copies(self):
        books = [
            Book(id=1, title="I, Robot", author="Isaac Asimov", status="to-read"),
            Book(id=2, title="  i,   robot ", author="ISAAC asimov", status="to-read"),
        ]

        result = recommend_next(books, count=2, rng=random.Random(0))

        self.assertEqual([b.id for b in result], [1])

    def test_returns_two_distinct_random_books_when_available(self):
        books = [
            Book(id=1, title="A", author="Author 1"),
            Book(id=2, title="B", author="Author 2"),
            Book(id=3, title="C", author="Author 3"),
            Book(id=4, title="D", author="Author 4"),
        ]

        first = recommend_next(books, count=2, rng=random.Random(42))
        second = recommend_next(books, count=2, rng=random.Random(42))
        other = recommend_next(books, count=2, rng=random.Random(7))

        self.assertEqual(len(first), 2)
        self.assertNotEqual(first[0].id, first[1].id)
        self.assertEqual([b.id for b in first], [b.id for b in second])
        self.assertNotEqual([b.id for b in first], [b.id for b in other])

    def test_reader_shelf_only_picks_from_eligible_unique_books(self):
        records = json.loads(READER_SHELF.read_text(encoding="utf-8"))
        books = [Book.from_dict(record) for record in records]
        eligible_ids = {6, 7, 9, 10, 12}

        for seed in range(20):
            result = recommend_next(books, count=2, rng=random.Random(seed))
            ids = [b.id for b in result]
            self.assertEqual(len(ids), 2)
            self.assertEqual(len(set(ids)), 2)
            self.assertTrue(set(ids).issubset(eligible_ids), ids)
