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

    def test_list_filters_by_status_preserving_format_and_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Foundation", "Isaac Asimov", "--status", "done")
        self.shelf("add", "Neuromancer", "William Gibson", "--status", "reading")

        reading = self.shelf("list", "--status", "reading")
        to_read = self.shelf("list", "--status", "to-read")
        done = self.shelf("list", "--status", "done")

        self.assertEqual(reading.returncode, 0, reading.stderr)
        self.assertEqual(reading.stdout.splitlines(), [
            "#2 [reading] Kindred by Octavia E. Butler",
            "#4 [reading] Neuromancer by William Gibson",
        ])
        self.assertEqual(to_read.returncode, 0, to_read.stderr)
        self.assertEqual(to_read.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
        ])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), [
            "#3 [done] Foundation by Isaac Asimov",
        ])

    def test_list_with_no_matching_books_prints_status_message_and_exits_0(self):
        empty_match = self.shelf("list", "--status", "reading")
        self.assertEqual(empty_match.returncode, 0, empty_match.stderr)
        self.assertEqual(empty_match.stdout, "No books with status reading.\n")

        self.shelf("add", "Dune", "Frank Herbert")
        no_done = self.shelf("list", "--status", "done")
        self.assertEqual(no_done.returncode, 0, no_done.stderr)
        self.assertEqual(no_done.stdout, "No books with status done.\n")

    def test_list_with_invalid_status_exits_2_and_lists_valid_values(self):
        result = self.shelf("list", "--status", "archived")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        for valid_status in ("to-read", "reading", "done"):
            self.assertIn(valid_status, result.stderr)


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


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
