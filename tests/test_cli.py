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


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)


class ImportCommandTest(ShelfTestCase):
    def write_csv(self, name: str, content: str) -> str:
        path = self.home / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def test_import_adds_new_books_including_quoted_commas(self):
        self.shelf("add", "Dune", "Frank Herbert")
        csv_file = self.write_csv(
            "books.csv",
            'title,author\n'
            'Piranesi,Susanna Clarke\n'
            '"I, Robot",Isaac Asimov\n',
        )

        result = self.shelf("import", csv_file)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Added #2 [to-read] Piranesi by Susanna Clarke",
            "Added #3 [to-read] I, Robot by Isaac Asimov",
        ])
        listed = self.shelf("list")
        self.assertEqual(listed.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [to-read] Piranesi by Susanna Clarke",
            "#3 [to-read] I, Robot by Isaac Asimov",
        ])

    def test_import_missing_file_fails_cleanly(self):
        result = self.shelf("import", "missing.csv")

        self.assertEqual(result.returncode, 1)
        self.assertIn("shelf: error: cannot read missing.csv:", result.stderr)

    def test_import_requires_title_and_author_header(self):
        csv_file = self.write_csv("bad_header.csv", "name,writer\nDune,Frank Herbert\n")

        result = self.shelf("import", csv_file)

        self.assertEqual(result.returncode, 1)
        self.assertIn("expected CSV header with title,author", result.stderr)
        self.assertFalse(self.shelf_path.exists())

    def test_import_rejects_incomplete_row_without_partial_save(self):
        csv_file = self.write_csv(
            "incomplete.csv",
            "title,author\n"
            "Piranesi,Susanna Clarke\n"
            "The Fifth Season,\n",
        )

        result = self.shelf("import", csv_file)

        self.assertEqual(result.returncode, 1)
        self.assertIn(":3: missing title or author", result.stderr)
        self.assertFalse(self.shelf_path.exists())
