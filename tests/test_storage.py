"""Exercise real SQLite connections in isolation."""

import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from relay.storage import check_sqlite


class StorageTests(unittest.TestCase):
    def test_in_memory_check_succeeds(self):
        check_sqlite()

    def test_file_check_creates_no_tables(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "test.sqlite3"
            check_sqlite(database)
            self.assertTrue(database.is_file())

            with closing(sqlite3.connect(database)) as connection:
                tables = connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
                self.assertEqual(tables, [])

    def test_missing_directory_raises_connection_error(self):
        with TemporaryDirectory() as directory:
            database = Path(directory) / "missing" / "test.sqlite3"
            with self.assertRaises(sqlite3.OperationalError):
                check_sqlite(database)
