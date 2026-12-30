"""Test startup and exit behaviour without opening a desktop window."""

import sqlite3
import unittest
from tkinter import TclError
from unittest.mock import patch

from relay import __main__ as app


class StartupTests(unittest.TestCase):
    def test_successful_start_and_shutdown(self):
        with patch.object(app, "run_board") as board:
            with self.assertLogs(level="INFO") as logs:
                self.assertEqual(app.main(), 0)

        board.assert_called_once_with()
        messages = [record.getMessage() for record in logs.records]
        self.assertIn("SQLite connection verified.", messages)
        self.assertEqual(messages[-1], "Relay closed.")

    def test_failed_database_check_prevents_window_opening(self):
        error = sqlite3.OperationalError("Cannot open database")
        with (
            patch.object(app, "check_sqlite", side_effect=error),
            patch.object(app, "run_board") as board,
            self.assertLogs(level="ERROR") as logs,
        ):
            self.assertEqual(app.main(), 1)

        board.assert_not_called()
        self.assertIn("SQLite startup check failed", logs.output[0])

    def test_window_failure_is_reported(self):
        error = TclError("No display")
        with patch.object(app, "run_board", side_effect=error):
            with self.assertLogs(level="ERROR") as logs:
                self.assertEqual(app.main(), 1)

        self.assertIn("Tkinter window failed", logs.output[0])
