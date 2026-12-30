"""Desktop number guessing game, with difficulty selector and guess history."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from guessing import LEVELS, GuessingGame
import theme as ui


class NumberGuessingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        ui.setup(self, "DEV LAB | Number Guess", "1050x690", (850, 620))
        self.game: GuessingGame | None = None
        self.selected = None
        self.guess_var = tk.StringVar()
        self.range_var = tk.StringVar(value="—")
        self.attempt_var = tk.StringVar(value="—")
        self.remaining_var = tk.StringVar(value="—")
        self.level_var = tk.StringVar(value="Choose a difficulty")
        self.feedback = tk.StringVar(value="Choose Easy, Medium or Hard to begin.")
        self.progress = tk.DoubleVar(value=0)
        self.level_buttons = {}
        ui.header(self, "05", "Number Guessing", "Find the hidden number before your attempts run out.")
        self._layout()
        self.update_controls()

    def _layout(self):
        menu = tk.Frame(self, bg=ui.BG)
        menu.pack(fill="x", padx=25, pady=(0, 12))
        for col, (key, level) in enumerate(LEVELS.items()):
            menu.grid_columnconfigure(col, weight=1, uniform="levels")
            frame = ui.panel(menu)
            frame.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 6,
                                                            0 if col == 2 else 6))
            top = tk.Frame(frame, bg=ui.PANEL)
            top.pack(fill="x", padx=11, pady=(9, 5))
            ui.label(top, level.name, size=17, bold=True).pack(side="left")
            ui.label(top, f"1–{level.upper}  /  {level.attempts} tries", size=9,
                     color=ui.MUTED).pack(side="right")
            btn = ui.button(frame, f"Play {level.name}", lambda choice=key: self.start(choice))
            btn.pack(fill="x", padx=11, pady=(0, 10))
            self.level_buttons[key] = btn

        content = tk.Frame(self, bg=ui.BG)
        content.pack(fill="both", expand=True, padx=25, pady=(0, 15))
        content.grid_columnconfigure(0, weight=1, uniform="body")
        content.grid_columnconfigure(1, weight=1, uniform="body")
        content.grid_rowconfigure(0, weight=1)
        play = ui.panel(content)
        play.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        history = ui.panel(content)
        history.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        ui.label(play, variable=self.level_var, color=ui.LAVENDER, size=10, bold=True).pack(anchor="w", padx=16, pady=(13, 3))
        ui.label(play, variable=self.range_var, size=28, bold=True).pack(anchor="w", padx=16, pady=(0, 8))
        numbers = tk.Frame(play, bg=ui.PANEL)
        numbers.pack(fill="x", padx=16, pady=(0, 6))
        for idx, (caption, var) in enumerate((("USED", self.attempt_var), ("REMAINING", self.remaining_var))):
            numbers.grid_columnconfigure(idx, weight=1, uniform="counts")
            card = tk.Frame(numbers, bg=ui.INPUT)
            card.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 4, 4 if idx == 0 else 0))
            ui.label(card, caption, color=ui.MUTED, size=9, bold=True, bg=ui.INPUT).pack(anchor="w", padx=10, pady=(6, 0))
            ui.label(card, variable=var, size=20, bold=True, bg=ui.INPUT).pack(anchor="w", padx=10, pady=(0, 6))
        self.bar = ttk.Progressbar(play, variable=self.progress, maximum=7,
                                   style="Lab.Horizontal.TProgressbar")
        self.bar.pack(fill="x", padx=16, pady=(2, 11))

        form = tk.Frame(play, bg=ui.PANEL)
        form.pack(fill="x", padx=13, pady=(0, 9))
        self.guess_entry = ui.entry(form, self.guess_var, width=8, font_size=16)
        self.guess_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=3)
        self.guess_entry.bind("<Return>", lambda _: self.submit())
        self.submit_btn = ui.button(form, "Submit guess", self.submit, primary=True)
        self.submit_btn.pack(side="left", padx=3)
        feedback_card = tk.Frame(play, bg=ui.INPUT)
        feedback_card.pack(fill="x", padx=16, pady=(0, 11))
        self.feedback_label = ui.label(feedback_card, variable=self.feedback,
                                       color=ui.LAVENDER, size=11, bold=True, bg=ui.INPUT,
                                       justify="left", anchor="w", wraplength=355)
        self.feedback_label.pack(fill="x", padx=11, pady=10)
        feedback_card.bind("<Configure>", lambda event: self.feedback_label.configure(
            wraplength=max(180, event.width-22)))
        self.restart_btn = ui.button(play, "New game / Same difficulty", self.restart)
        self.restart_btn.pack(fill="x", padx=16, pady=(0, 13))

        ui.label(history, "Guess history", size=15, bold=True).pack(anchor="w", padx=13, pady=(12, 8))
        tableframe = tk.Frame(history, bg=ui.PANEL)
        tableframe.pack(fill="both", expand=True, padx=10, pady=(0, 11))
        tableframe.grid_columnconfigure(0, weight=1)
        tableframe.grid_rowconfigure(0, weight=1)
        self.table = ttk.Treeview(tableframe, show="headings", selectmode="none",
                                  style="Lab.Treeview",
                                  columns=("no", "guess", "hint", "left"))
        for key, text, width, stretch in (("no", "#", 42, False), ("guess", "GUESS", 62, False),
                                          ("hint", "RESULT", 145, True), ("left", "LEFT", 55, False)):
            self.table.heading(key, text=text)
            self.table.column(key, width=width, minwidth=width, stretch=stretch, anchor="center")
        self.table.tag_configure("correct", foreground=ui.GREEN, background="#192D29")
        self.table.tag_configure("low", foreground=ui.LAVENDER)
        self.table.tag_configure("high", foreground=ui.AMBER)
        scroll = ttk.Scrollbar(tableframe, orient="vertical", command=self.table.yview,
                               style="Lab.Vertical.TScrollbar")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

    def start(self, key):
        self.selected = key
        self.game = GuessingGame(LEVELS[key])
        self.table.delete(*self.table.get_children())
        self.guess_var.set("")
        self.feedback.set(f"Enter a whole number in the selected range.")
        self.feedback_label.configure(fg=ui.LAVENDER)
        self.bar.configure(maximum=self.game.level.attempts)
        self.update_controls()
        self.guess_entry.focus_set()

    def restart(self):
        if self.selected is not None:
            self.start(self.selected)

    def update_controls(self):
        active = self.game is not None and self.game.state == "playing"
        self.guess_entry.configure(state="normal" if active else "disabled")
        self.submit_btn.configure(state="normal" if active else "disabled")
        self.restart_btn.configure(state="normal" if self.game is not None else "disabled")
        for key, btn in self.level_buttons.items():
            btn.configure(text=("● " if key == self.selected else "Play ") + LEVELS[key].name)
        if self.game is None:
            return
        self.level_var.set(f"{self.game.level.name.upper()} • Guess the number")
        self.range_var.set(f"1 — {self.game.level.upper}")
        self.attempt_var.set(str(len(self.game.history)))
        self.remaining_var.set(str(self.game.remaining))
        self.progress.set(len(self.game.history))

    def submit(self):
        if self.game is None or self.game.state != "playing":
            return
        try:
            result = self.game.guess(int(self.guess_var.get().strip()))
        except ValueError:
            self.feedback.set(f"Enter an integer from 1 to {self.game.level.upper}. No attempt used.")
            self.feedback_label.configure(fg=ui.RED)
            return
        self.guess_var.set("")
        hint = {"low": "Too low", "high": "Too high", "correct": "Correct"}[result.outcome]
        self.table.insert("", "end", values=(result.attempt, result.value, hint, result.remaining),
                          tags=(result.outcome,))
        if self.game.state == "won":
            self.feedback.set(f"You won! The number was {self.game.target}. Attempts used: {result.attempt}.")
            self.feedback_label.configure(fg=ui.GREEN)
        elif self.game.state == "lost":
            self.feedback.set(f"{hint}. Game over — the number was {self.game.target}.")
            self.feedback_label.configure(fg=ui.RED)
        else:
            self.feedback.set(f"{hint} — guess {'higher' if result.outcome == 'low' else 'lower'}. {result.remaining} left.")
            self.feedback_label.configure(fg=ui.LAVENDER if result.outcome == "low" else ui.AMBER)
        self.update_controls()


if __name__ == "__main__":
    NumberGuessingApp().mainloop()
