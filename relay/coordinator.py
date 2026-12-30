"""Coordinate the owner's registration and objective edits."""

import logging
import sqlite3

from .project import InvalidProject, Project
from .storage import ProjectConflict, ProjectStore


class SaveError(Exception):
    """An owner-facing explanation for an unsuccessful save."""


class ProjectCoordinator:
    def __init__(self, store: ProjectStore):
        self._store = store
        self.project = store.open_project()

    def save(self, name: str, objective: str) -> None:
        """Keep the last committed snapshot until storage confirms the write."""
        try:
            if self.project is None:
                candidate = Project.register(name, objective)
                self._store.register(candidate)
            else:
                if name != self.project.name:
                    raise InvalidProject("A game is already registered.")
                candidate = self.project.with_objective(objective)
                self._store.update_objective(candidate)
        except ProjectConflict as error:
            raise SaveError(
                "The registration changed elsewhere. Copy your edits and reopen "
                "Relay to see the latest save."
            ) from error
        except (OSError, sqlite3.Error) as error:
            logging.error("Project save failed (%s).", type(error).__name__)
            raise SaveError(
                "Could not save. Check storage access and free space, then retry."
            ) from error
        self.project = candidate
