"""One registered game and its current development objective."""

from dataclasses import dataclass


class InvalidProject(ValueError):
    """A field needs correction before the project can be saved."""


@dataclass(frozen=True)
class Project:
    name: str
    objective: str
    revision: int = 1

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidProject("Enter a game name.")
        if any(character in self.name for character in "\r\n\0"):
            raise InvalidProject("Use a single line for the game name.")
        if not self.objective.strip():
            raise InvalidProject("Enter a development objective.")
        if "\0" in self.objective:
            raise InvalidProject("Remove the null character from the objective.")
        if self.revision < 1:
            raise InvalidProject("Invalid project revision.")

    @classmethod
    def register(cls, name: str, objective: str) -> Project:
        return cls(name.strip(), objective.strip())

    def with_objective(self, objective: str) -> Project:
        return Project(self.name, objective.strip(), self.revision + 1)
