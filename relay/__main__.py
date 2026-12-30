"""Start Relay with python -m relay."""

import logging
import sqlite3
from tkinter import TclError

from .board import run_board
from .coordinator import ProjectCoordinator
from .storage import ProjectStore, default_database


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.info("Starting Relay.")

    try:
        coordinator = ProjectCoordinator(ProjectStore(default_database()))
    except (OSError, sqlite3.Error) as error:
        logging.error(
            "Could not open Relay data (%s). Check storage access and database "
            "compatibility before restarting. Keep the existing database.",
            type(error).__name__,
        )
        return 1

    logging.info("Project storage ready.")
    try:
        run_board(coordinator)
    except TclError as error:
        logging.error("Tkinter window failed (%s).", type(error).__name__)
        return 1

    logging.info("Relay closed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
