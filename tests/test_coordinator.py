"""Exercise the registration workflow independently of Tkinter."""

import sqlite3
import unittest
from unittest.mock import create_autospec

from relay.coordinator import ProjectCoordinator, SaveError
from relay.project import InvalidProject, Project
from relay.storage import ProjectConflict, ProjectStore


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.store = create_autospec(ProjectStore, instance=True)
        self.store.open_project.return_value = None
        self.coordinator = ProjectCoordinator(self.store)
        self.game = Project("Lantern Vale", "Add gate")

    def test_register_then_edit_existing_project(self):
        self.coordinator.save(" Lantern Vale ", "Add gate")
        self.assertEqual(self.coordinator.project, self.game)
        self.coordinator.save("Lantern Vale", "  Test gate  ")
        edited = Project("Lantern Vale", "Test gate", 2)
        self.store.register.assert_called_once_with(self.game)
        self.store.update_objective.assert_called_once_with(edited)
        self.assertEqual(self.coordinator.project, edited)

    def test_invalid_input_never_reaches_storage(self):
        with self.assertRaises(InvalidProject):
            self.coordinator.save("Vale", " ")
        self.store.register.assert_not_called()
        self.assertIsNone(self.coordinator.project)
        self.coordinator.save("Vale", "Add gate")
        with self.assertRaises(InvalidProject):
            self.coordinator.save("Vale", "\n")
        self.store.update_objective.assert_not_called()

    def test_failed_initial_save_keeps_form_unregistered(self):
        self.store.register.side_effect = ProjectConflict
        with self.assertRaisesRegex(SaveError, "reopen"):
            self.coordinator.save("Moon", "Add sky")
        self.assertIsNone(self.coordinator.project)

    def test_second_game_cannot_change_the_first_games_objective(self):
        self.coordinator.save("Lantern Vale", "Add gate")
        with self.assertRaises(InvalidProject):
            self.coordinator.save("Moon", "Add sky")
        self.store.update_objective.assert_not_called()
        self.assertEqual(self.coordinator.project, self.game)

    def test_failed_edit_preserves_last_save_and_hides_input(self):
        self.coordinator.save("Lantern Vale", "Add gate")
        self.store.update_objective.side_effect = sqlite3.OperationalError("Lantern Vale")
        with self.assertLogs(level="ERROR") as logs, self.assertRaises(SaveError) as failure:
            self.coordinator.save("Lantern Vale", "Test bridge")
        self.assertEqual(self.coordinator.project, self.game)
        for value in ("Lantern Vale", "Test bridge"):
            self.assertNotIn(value, logs.output[0])
            self.assertNotIn(value, str(failure.exception))
