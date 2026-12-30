"""Exercise real SQLite connections in isolation."""

import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from relay.project import Project
from relay.storage import ProjectConflict, ProjectStore, check_sqlite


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


class ProjectStoreTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.path = root / "data #1" / "relay.sqlite3"
        self.store = ProjectStore(self.path)
        self.game = Project.register("Lantern's Vale", "Finish café.\nAdd gate.")
        self.assertIsNone(self.store.open_project())

    def test_registration_and_edit_survive_reopening(self):
        self.store.register(self.game)
        reopened = ProjectStore(self.path)
        self.assertEqual(reopened.open_project(), self.game)
        edited = self.game.with_objective("Test the gate")
        reopened.update_objective(edited)
        self.assertEqual(ProjectStore(self.path).open_project(), edited)

    def test_duplicate_registration_preserves_original(self):
        self.store.register(self.game)
        with self.assertRaises(ProjectConflict):
            ProjectStore(self.path).register(Project.register("Moon", "Add sky"))
        self.assertEqual(self.store.open_project(), self.game)

    def test_database_itself_forbids_another_id(self):
        with closing(sqlite3.connect(self.path)) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO project VALUES (2, 'Moon', 'Add sky', 1)")

    def test_stale_edit_cannot_overwrite_a_newer_save(self):
        self.store.register(self.game)
        other = ProjectStore(self.path)
        stale = other.open_project()
        latest = self.game.with_objective("Finish the bridge")
        self.store.update_objective(latest)
        with self.assertRaises(ProjectConflict):
            other.update_objective(stale.with_objective("Add scenery"))
        self.assertEqual(other.open_project(), latest)

    def test_busy_database_leaves_previous_save_intact(self):
        self.store.register(self.game)
        with closing(sqlite3.connect(self.path)) as lock:
            lock.execute("BEGIN IMMEDIATE")
            with self.assertRaises(sqlite3.OperationalError):
                self.store.update_objective(self.game.with_objective("Add sky"))
        self.assertEqual(self.store.open_project(), self.game)

    def test_missing_file_during_save_is_not_recreated(self):
        self.path.rename(self.path.with_suffix(".moved"))
        with self.assertRaises(sqlite3.OperationalError):
            self.store.register(self.game)
        self.assertFalse(self.path.exists())

    def test_newer_schema_is_neither_read_nor_overwritten(self):
        self.store.register(self.game)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("PRAGMA user_version = 2")
        original = self.path.read_bytes()
        with self.assertRaises(sqlite3.DatabaseError):
            self.store.open_project()
        with self.assertRaises(sqlite3.DatabaseError):
            self.store.update_objective(self.game.with_objective("Add sky"))
        self.assertEqual(self.path.read_bytes(), original)

    def test_unknown_database_and_corrupt_file_are_preserved(self):
        foreign = self.path.with_name("foreign.sqlite3")
        with closing(sqlite3.connect(foreign)) as db:
            db.execute("CREATE TABLE unrelated (value TEXT)")
        corrupt = self.path.with_name("corrupt.sqlite3")
        corrupt.write_bytes(b"invalid database")
        for path in [foreign, corrupt]:
            with self.subTest(path=path):
                original = path.read_bytes()
                with self.assertRaises(sqlite3.DatabaseError):
                    ProjectStore(path).open_project()
                self.assertEqual(path.read_bytes(), original)

    def test_invalid_saved_objective_is_not_an_empty_registration(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO project VALUES (1, 'Moon', ?, 1)", ("\t",))
        with self.assertRaises(sqlite3.DatabaseError):
            self.store.open_project()

    def test_failed_write_rolls_back_before_retry(self):
        self.store.register(self.game)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("""
                CREATE TRIGGER fail_save AFTER UPDATE ON project BEGIN
                    SELECT RAISE(FAIL, 'simulated write failure');
                END
            """)
            edited = self.game.with_objective("Finish the bridge")
            with self.assertRaises(sqlite3.IntegrityError):
                self.store.update_objective(edited)
            self.assertEqual(self.store.open_project(), self.game)
            db.execute("DROP TRIGGER fail_save")
        self.store.update_objective(edited)
        self.assertEqual(self.store.open_project(), edited)
