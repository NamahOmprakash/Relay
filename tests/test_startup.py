"""Test startup and exit behaviour without opening a desktop window."""

import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import TclError
from unittest.mock import patch

from relay import __main__ as app
from relay.project import Project


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(Path, "home", return_value=self.home))

    def test_successful_start_and_shutdown(self):
        with patch.object(app, "run_board") as board:
            with self.assertLogs(level="INFO") as logs:
                self.assertEqual(app.main(), 0)

        board.assert_called_once()
        self.assertIsNone(board.call_args.args[0].project)
        self.assertTrue((self.home / ".relay" / "relay.sqlite3").is_file())
        messages = [record.getMessage() for record in logs.records]
        self.assertIn("Project storage ready.", messages)
        self.assertEqual(messages[-1], "Relay closed.")

    def test_restart_supplies_saved_project_to_board(self):
        with patch.object(app, "run_board") as board, self.assertLogs(level="INFO"):
            self.assertEqual(app.main(), 0)
            first = board.call_args.args[0]
            first.save("Lantern Vale", "Add a gate")
            self.assertEqual(app.main(), 0)
            second = board.call_args.args[0]
            self.assertIsNot(second, first)
            self.assertEqual(second.project, Project("Lantern Vale", "Add a gate"))

    def test_failed_database_check_prevents_window_opening(self):
        error = sqlite3.OperationalError("Cannot open database")
        with (
            patch.object(app.ProjectStore, "open_project", side_effect=error),
            patch.object(app, "run_board") as board,
            self.assertLogs(level="ERROR") as logs,
        ):
            self.assertEqual(app.main(), 1)

        board.assert_not_called()
        self.assertIn("Could not open Relay data", logs.output[0])

    def test_directory_unavailable_preserves_file_and_hides_path(self):
        blocked = self.home / ".relay"
        blocked.write_text("occupied")
        with patch.object(app, "run_board") as board, self.assertLogs(level="ERROR") as logs:
            self.assertEqual(app.main(), 1)
        board.assert_not_called()
        self.assertNotIn(str(self.home), logs.output[0])
        self.assertEqual(blocked.read_text(), "occupied")

    def test_window_failure_is_reported(self):
        error = TclError("No display")
        with patch.object(app, "run_board", side_effect=error):
            with self.assertLogs(level="ERROR") as logs:
                self.assertEqual(app.main(), 1)

        self.assertIn("Tkinter window failed", logs.output[0])
