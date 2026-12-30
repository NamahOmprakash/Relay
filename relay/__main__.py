"""Start Relay with python -m relay."""

import logging
import sqlite3
from tkinter import TclError

from .board import run_board
from .storage import check_sqlite


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.info("Starting Relay.")

    # Only show a successful startup after the database check has passed.
    try:
        check_sqlite()
    except sqlite3.Error as error:
        logging.error("SQLite startup check failed: %s", error)
        return 1

    logging.info("SQLite connection verified.")
    try:
        run_board()
    except TclError as error:
        logging.error("Tkinter window failed: %s", error)
        return 1

    logging.info("Relay closed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
