# Relay

**A personal AI-assisted development board for unfinished projects.**

Relay is designed to help developers continue useful work during periods when they are unavailable. Its first use case focuses on game development.

## Run the desktop application

Register one game, save its development objective and return to it after restarting Relay. The desktop app uses only the Python standard library. Task management, scheduling and AI integrations are planned.

### Set up on macOS

Use Python 3.14 with Tkinter and SQLite 3.37 or later for strict tables. From the project root, create a virtual environment once, then activate it and check the interpreter.

```sh
python3.14 -m venv .venv
source .venv/bin/activate
python --version
python -m tkinter
```

Expect Python 3.14 and a Tk demo window. Close the demo to return to the terminal. If the demo fails, check that your Python installation includes Tk and that you are running in a graphical desktop session.

### Start Relay

In a new terminal, run `source .venv/bin/activate` again from the project root. No package installation is required.

```sh
python -m relay
```

### Register a game

1. Enter a game name and a current development objective. For example, a fictional game called *Lantern Vale* might have the objective “Complete the tutorial and test the first gate.”
2. Select **Register game**. Both fields are required. Check the name before saving because it stays fixed after registration.
3. Use **Close** or the window close control. Run `python -m relay` again to see the saved name and objective.
4. Choose **Edit objective**, then **Save changes** or **Cancel**. Closing with unsaved changes asks for confirmation.

### Where Relay saves your data

Relay stores the registration in `~/.relay/relay.sqlite3` under your home directory. Checkouts run by the same user share this database. Registration requires no game files, credentials or network access.

If a save fails, your draft stays in the window. If another window saved first, copy your draft before reopening Relay to see the latest version. If Relay cannot open its database, it logs an error in the terminal and exits. Keep the database intact and check directory access and version compatibility.

### Run the tests

```sh
python -m unittest discover -s tests -v
```

The tests use real in-memory and temporary SQLite databases, including for restart, conflicting edits and failed writes. Startup tests substitute the window function. To exercise the desktop interface, follow the registration steps above or edit and cancel an existing objective.

Setup, launch, shutdown and tests were verified on Apple Silicon with macOS 27.3, Python 3.14.0, Tk 8.6.17 and SQLite 3.50.4. Other platforms remain unverified.

## The problem

Developers often have unfinished tasks and access to AI assistants but forget to initiate work before becoming occupied with other responsibilities.

Returning to an unchanged project can make it harder to regain momentum. Uncontrolled automation can introduce additional problems through unwanted changes, excessive review effort and resource consumption.

## The proposed solution

A developer could use Relay in six steps.

1. Register a game and define its development objective.
2. Create tasks and specify permitted actions.
3. Configure resource limits and scheduling preferences.
4. Allow eligible tasks to begin automatically.
5. Review isolated results, evidence and limitations.
6. Accept, reject or defer results while retaining control over integration.

## Intended first release

- One project owner and one game.
- One working AI agent and one authorised resource.
- Task prioritisation and independent suggestions.
- Usage pacing and near-reset scheduling.
- Configurable review budgets and resource protection.
- Isolated experiments and basic verification.
- Persistent execution history and interruption reporting.

## Technology choices

| Area | Technology |
|---|---|
| Language | Python 3.14 |
| Desktop interface | Tkinter |
| Database | SQLite |
| Scheduling (planned) | Python scheduling |
| Testing | unittest |
| Diagnostics | Python logging |

## Development status

Registration and objective editing run locally. The first planned demonstration of task execution will use simulated agent responses and resource information.

Live autonomous execution requires further validation of provider permissions, resource protection and game isolation.
