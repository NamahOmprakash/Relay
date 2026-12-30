"""Relay's registration and objective window."""

import tkinter as tk
from tkinter import messagebox, ttk

from .coordinator import ProjectCoordinator, SaveError
from .project import InvalidProject


class ProjectBoard:
    def __init__(self, window: tk.Tk, coordinator: ProjectCoordinator):
        self.window = window
        self.coordinator = coordinator
        window.title("Relay")
        window.protocol("WM_DELETE_WINDOW", self.close)

        frame = ttk.Frame(window, padding=24)
        frame.pack(fill="both", expand=True)
        self.heading = ttk.Label(frame, font="TkHeadingFont")
        self.heading.pack(anchor="w")
        ttk.Label(frame, text="Game name").pack(anchor="w", pady=(18, 4))
        self.name = ttk.Entry(frame)
        self.name.pack(fill="x")

        ttk.Label(frame, text="Current development objective").pack(
            anchor="w", pady=(14, 4)
        )
        editor = ttk.Frame(frame)
        editor.pack(fill="both", expand=True)
        self.objective = tk.Text(
            editor, width=52, height=6, wrap="word", font="TkTextFont",
            padx=6, pady=6, undo=True,
        )
        scrollbar = ttk.Scrollbar(editor, command=self.objective.yview)
        self.objective.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.objective.pack(fill="both", expand=True)
        self.objective.bind("<Tab>", self._focus_next)

        self.feedback = ttk.Label(frame, wraplength=360)
        self.feedback.pack(anchor="w", pady=(12, 0))
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(14, 0))
        ttk.Button(actions, text="Close", command=self.close).pack(side="left")
        self.primary = ttk.Button(actions, command=self._primary_action)
        self.primary.pack(side="right")
        self.cancel = ttk.Button(actions, text="Cancel", command=self.show_project)
        self.show_project()
        window.update_idletasks()
        window.minsize(window.winfo_reqwidth(), window.winfo_reqheight())

    def _primary_action(self) -> None:
        if self.objective["state"] == "disabled":
            self.edit()
        else:
            self.save()

    def _focus_next(self, event: tk.Event) -> str:
        event.widget.tk_focusNext().focus_set()
        return "break"

    def show_project(self) -> None:
        """Restore the saved values, including after cancelling an edit."""
        project = self.coordinator.project
        self.cancel.pack_forget()
        self.feedback.configure(text="")
        self.name.configure(state="normal")
        self.name.delete(0, "end")
        self.objective.configure(state="normal")
        self.objective.delete("1.0", "end")
        if project is None:
            self.heading.configure(text="Register your game")
            self.primary.configure(text="Register game")
            self.name.focus_set()
        else:
            self.heading.configure(text="Registered game")
            self.name.insert(0, project.name)
            self.name.configure(state="readonly")
            self.objective.insert("1.0", project.objective)
            self.objective.configure(state="disabled")
            self.primary.configure(text="Edit objective")
            self.primary.focus_set()
        self.objective.edit_reset()

    def edit(self) -> None:
        self.heading.configure(text="Edit objective")
        self.feedback.configure(text="")
        self.objective.configure(state="normal")
        self.objective.focus_set()
        self.primary.configure(text="Save changes")
        self.cancel.pack(side="right", padx=8)

    def _objective_text(self) -> str:
        # Exclude the final newline Tk always adds to a Text widget.
        return self.objective.get("1.0", "end-1c")

    def save(self) -> None:
        try:
            self.coordinator.save(self.name.get(), self._objective_text())
        except (InvalidProject, SaveError) as error:
            self.feedback.configure(text=str(error))
            return
        self.show_project()
        self.feedback.configure(text="Saved on this device.")

    def close(self) -> None:
        project = self.coordinator.project
        if project is None:
            changed = bool(self.name.get() or self._objective_text())
        else:
            changed = self._objective_text() != project.objective
        if changed and not messagebox.askyesno(
            "Unsaved changes", "Discard unsaved changes and close Relay?",
            parent=self.window, default=messagebox.NO,
        ):
            return
        self.window.destroy()


def run_board(coordinator: ProjectCoordinator) -> None:
    window = tk.Tk()
    ProjectBoard(window, coordinator)
    window.mainloop()
