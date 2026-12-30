# Relay

**A personal AI-assisted development board for unfinished projects.**

Relay is designed to help developers continue useful work during periods when they are unavailable. Its first use case focuses on game development.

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
| Scheduling | Python scheduling |
| Testing | unittest |
| Diagnostics | Python logging |

## Development status

Product discovery, requirements engineering, technology investigation and architecture design are complete.

Implementation has not started. The initial planned demonstration will use simulated agent responses and resource information.

Live autonomous execution requires further validation of provider permissions, resource protection and game isolation.

There is currently no runnable release.
