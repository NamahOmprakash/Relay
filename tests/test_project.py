"""Project validation without a database or desktop."""

import unittest

from relay.project import InvalidProject, Project


class ProjectTests(unittest.TestCase):
    def test_trims_edges_and_preserves_internal_formatting(self):
        project = Project.register("  Lantern Vale  ", "  Finish level 1.\n  Add a gate.  ")
        self.assertEqual(project, Project("Lantern Vale", "Finish level 1.\n  Add a gate."))

    def test_rejects_empty_fields_and_multiline_names(self):
        for name, objective in [
            ("", "Build"), (" \t", "Build"), ("A\nB", "Build"),
            ("Vale", ""), ("Vale", "\n\u2003"), ("Vale", "A\0B"),
        ]:
            with self.subTest(name=name, objective=objective), self.assertRaises(InvalidProject):
                Project.register(name, objective)

    def test_edit_preserves_original_and_requires_valid_objective(self):
        original = Project.register("Vale", "Add a gate")
        self.assertEqual(original.with_objective("  Test  "), Project("Vale", "Test", 2))
        with self.assertRaises(InvalidProject):
            original.with_objective("\t")
        self.assertEqual(original, Project("Vale", "Add a gate"))
