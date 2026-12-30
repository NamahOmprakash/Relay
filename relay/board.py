"""Relay's desktop window."""

import tkinter as tk
from tkinter import ttk


def run_board() -> None:
    window = tk.Tk()
    window.title("Relay")
    window.resizable(False, False)

    frame = ttk.Frame(window, padding=(40, 24))
    frame.pack()
    ttk.Label(frame, text="Startup complete", font="TkHeadingFont").pack()
    ttk.Label(frame, text="SQLite connection verified.").pack(pady=(6, 18))
    close_button = ttk.Button(frame, text="Close", command=window.destroy)
    close_button.pack()
    close_button.focus_set()

    window.mainloop()
