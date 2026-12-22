from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class NextCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "Your shelf is empty. Add a book with: shelf add TITLE AUTHOR\n",
        )

    def test_no_eligible_books_explains_there_are_none_to_recommend(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        self.shelf("add", "Dune", "Frank Herbert", "--status", "to-read")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout,
            "No unread books to recommend. Add a book with: shelf add TITLE AUTHOR\n",
        )

    def test_single_eligible_book_is_shown(self):
        self.shelf("add", "I, Robot", "Isaac Asimov")

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "Next up:",
                "#1 [to-read] I, Robot by Isaac Asimov",
            ],
        )

    def test_two_distinct_eligible_books_are_shown_excluding_duplicates_and_reading(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Dune", "Frank Herbert", "--status", "to-read")
        self.shelf("add", "I, Robot", "Isaac Asimov")
        self.shelf("add", "Babel", "R. F. Kuang")
        self.shelf("add", "Project Hail Mary", "Andy Weir")

        result = self.shelf("next")

        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "Next up:")
        self.assertEqual(len(lines), 3)
        eligible = {
            "#4 [to-read] I, Robot by Isaac Asimov",
            "#5 [to-read] Babel by R. F. Kuang",
            "#6 [to-read] Project Hail Mary by Andy Weir",
        }
        self.assertEqual(len(set(lines[1:])), 2)
        self.assertTrue(set(lines[1:]).issubset(eligible), lines)

    def test_finish_with_next_excludes_just_finished_book_and_its_duplicate(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        self.shelf("add", "Dune", "Frank Herbert", "--status", "to-read")
        self.shelf("add", "I, Robot", "Isaac Asimov")

        result = self.shelf("finish", "1", "--next")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "Finished #1 [done] Dune by Frank Herbert",
                "Next up:",
                "#3 [to-read] I, Robot by Isaac Asimov",
            ],
        )


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
