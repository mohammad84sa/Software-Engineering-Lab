"""Purple-themed password checker with an interactive rule checklist."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from passwords import DEFAULT_LENGTH, MIN_LENGTH, RULES, assess, generate_password
import theme as ui


class PasswordLab(tk.Tk):
    def __init__(self):
        super().__init__()
        ui.setup(self, "DEV LAB | Password Lab", "990x700", (840, 620))
        self.password = tk.StringVar()
        self.suggestion = tk.StringVar()
        self.length = tk.StringVar(value=str(DEFAULT_LENGTH))
        self.show_password = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="Enter a password to check the requirements.")
        self.score = tk.StringVar(value="0 / 5")
        self.assessment_title = tk.StringVar(value="Not checked")
        self.progress = tk.DoubleVar(value=0)
        self.rows = {}
        ui.header(self, "04", "Password Lab", "Check five required conditions and generate a random compliant password.")
        self._layout()
        self.password.trace_add("write", self.input_changed)
        self.update_assessment()
        self.password_entry.focus_set()
        self.protocol("WM_DELETE_WINDOW", self.close)

    def _layout(self):
        body = tk.Frame(self, bg=ui.BG)
        body.pack(fill="both", expand=True, padx=25, pady=(0, 10))
        body.grid_columnconfigure(0, weight=1, uniform="columns")
        body.grid_columnconfigure(1, weight=1, uniform="columns")
        body.grid_rowconfigure(0, weight=1)
        left = ui.panel(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        right = ui.panel(body)
        right.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        ui.label(left, "CHECK PASSWORD", color=ui.LAVENDER, size=9, bold=True).pack(anchor="w", padx=17, pady=(16, 5))
        ui.label(left, "Your password", size=18, bold=True).pack(anchor="w", padx=17, pady=(0, 8))
        self.password_entry = ui.entry(left, self.password, show="•", font_size=13)
        self.password_entry.pack(fill="x", padx=17, ipady=9)
        self.password_entry.bind("<Return>", lambda _: self.check())
        self.toggle = tk.Checkbutton(left, text="Show password", variable=self.show_password,
                                     command=self.toggle_visibility, bg=ui.PANEL, fg=ui.TEXT,
                                     activebackground=ui.PANEL, activeforeground=ui.TEXT,
                                     selectcolor=ui.INPUT, font=(ui.FONT, 10), anchor="w")
        self.toggle.pack(anchor="w", padx=14, pady=(5, 6))

        controls = tk.Frame(left, bg=ui.PANEL)
        controls.pack(fill="x", padx=14, pady=(0, 14))
        ui.button(controls, "Check password", self.check, primary=True).pack(side="left", fill="x", expand=True, padx=3)
        ui.button(controls, "Clear", self.clear).pack(side="left", padx=3)
        tk.Frame(left, bg=ui.BORDER, height=1).pack(fill="x", padx=17, pady=(0, 12))
        ui.label(left, "RANDOM SUGGESTION", color=ui.LAVENDER, size=9, bold=True).pack(anchor="w", padx=17)
        ui.label(left, "Generator", size=18, bold=True).pack(anchor="w", padx=17, pady=(3, 5))
        self.generated_entry = ui.entry(left, self.suggestion, font_size=12)
        self.generated_entry.configure(state="readonly", readonlybackground=ui.INPUT)
        self.generated_entry.pack(fill="x", padx=17, ipady=8, pady=(1, 9))
        gen_row = tk.Frame(left, bg=ui.PANEL)
        gen_row.pack(fill="x", padx=14, pady=(0, 8))
        ui.label(gen_row, "Length", color=ui.MUTED).pack(side="left", padx=3)
        spin = tk.Spinbox(gen_row, from_=MIN_LENGTH, to=64, textvariable=self.length,
                          width=4, bg=ui.INPUT, fg=ui.TEXT, insertbackground=ui.TEXT,
                          buttonbackground=ui.INPUT, relief="flat", font=(ui.FONT, 11),
                          highlightthickness=1, highlightbackground=ui.BORDER)
        spin.pack(side="left", padx=4, ipady=6)
        ui.button(gen_row, "Generate", self.generate, primary=True).pack(side="right", padx=3)
        gen_actions = tk.Frame(left, bg=ui.PANEL)
        gen_actions.pack(fill="x", padx=14, pady=(0, 12))
        self.copy_button = ui.button(gen_actions, "Copy suggestion", self.copy)
        self.use_button = ui.button(gen_actions, "Use in checker", self.use)
        self.copy_button.pack(side="left", fill="x", expand=True, padx=3)
        self.use_button.pack(side="left", fill="x", expand=True, padx=3)
        self._enable_suggestion(False)

        ui.label(right, "REQUIREMENT ANALYSIS", color=ui.LAVENDER, size=9, bold=True).pack(anchor="w", padx=17, pady=(16, 6))
        self.result_label = ui.label(right, variable=self.assessment_title,
                                     size=20, bold=True, color=ui.MUTED)
        self.result_label.pack(anchor="w", padx=17)
        ui.label(right, variable=self.score, color=ui.MUTED, size=11).pack(anchor="w", padx=17, pady=(0, 6))
        ttk.Progressbar(right, maximum=5, variable=self.progress,
                        style="Lab.Horizontal.TProgressbar").pack(fill="x", padx=17, pady=(0, 15))
        for key, title in RULES:
            row = tk.Frame(right, bg=ui.INPUT)
            row.pack(fill="x", padx=17, pady=(0, 7))
            marker = ui.label(row, "FAIL", size=9, bold=True, color=ui.RED,
                              width=7, bg=ui.INPUT)
            marker.pack(side="left", padx=(4, 1), pady=10)
            description = ui.label(row, title, size=10, bg=ui.INPUT, anchor="w",
                                   justify="left", wraplength=250)
            description.pack(side="left", fill="both", expand=True, pady=9, padx=(0, 8))
            row.bind("<Configure>", lambda event, widget=description:
                     widget.configure(wraplength=max(120, event.width-83)))
            self.rows[key] = marker
        ui.label(right, "Passing the five exercise rules is not a guarantee of security.",
                 color=ui.MUTED, size=9, wraplength=365, justify="left").pack(anchor="w", padx=17, pady=(6, 12))

        foot = tk.Frame(self, bg=ui.BG)
        foot.pack(fill="x", padx=26, pady=(0, 13))
        ui.label(foot, variable=self.status, color=ui.MUTED, bg=ui.BG, size=9,
                 anchor="w", wraplength=700, justify="left").pack(side="left", fill="x", expand=True)
        ui.label(foot, "LOCAL ONLY", color=ui.LAVENDER, bg=ui.BG, size=9, bold=True).pack(side="right")

    def input_changed(self, *_):
        self.update_assessment()
        self.status.set("Requirements updated. Press Check password for the result.")

    def update_assessment(self):
        value = self.password.get()
        result = assess(value)
        self.score.set(f"{result.passed} / 5 requirements")
        self.progress.set(result.passed)
        for key, passed in result.checks.items():
            self.rows[key].configure(text="PASS" if passed else "FAIL",
                                     fg=ui.GREEN if passed else ui.RED)
        if not value:
            self.assessment_title.set("Not checked")
            self.result_label.configure(fg=ui.MUTED)
        elif result.meets_requirements:
            self.assessment_title.set("Meets all requirements")
            self.result_label.configure(fg=ui.GREEN)
        else:
            self.assessment_title.set("Weak password")
            self.result_label.configure(fg=ui.RED)
        return result

    def toggle_visibility(self):
        self.password_entry.configure(show="" if self.show_password.get() else "•")

    def check(self):
        result = self.update_assessment()
        if result.meets_requirements:
            self.status.set("Password satisfies all five exercise requirements.")
        else:
            self.assessment_title.set("Weak password")
            self.result_label.configure(fg=ui.RED)
            if self.generate():
                self.status.set("Weak password — missing rules are marked FAIL; a suggestion is ready.")

    def generate(self):
        try:
            length = int(self.length.get())
            if not MIN_LENGTH <= length <= 64:
                raise ValueError
        except (tk.TclError, ValueError):
            self.status.set("Enter an integer length between 8 and 64.")
            return False
        self.suggestion.set(generate_password(length))
        self._enable_suggestion(True)
        self.status.set("A new password satisfying all five rules was generated locally.")
        return True

    def _enable_suggestion(self, enabled):
        self.copy_button.configure(state="normal" if enabled else "disabled")
        self.use_button.configure(state="normal" if enabled else "disabled")

    def use(self):
        if self.suggestion.get():
            self.password.set(self.suggestion.get())
            self.show_password.set(False)
            self.toggle_visibility()
            self.status.set("Suggestion checked — all five conditions are satisfied.")

    def copy(self):
        if self.suggestion.get():
            self.clipboard_clear()
            self.clipboard_append(self.suggestion.get())
            self.status.set("Suggestion copied. Other applications may read the clipboard.")

    def clear(self):
        self.password.set("")
        self.suggestion.set("")
        self.show_password.set(False)
        self.toggle_visibility()
        self._enable_suggestion(False)
        self.status.set("Input and suggestion cleared.")
        self.password_entry.focus_set()

    def close(self):
        self.password.set("")
        self.suggestion.set("")
        self.destroy()


if __name__ == "__main__":
    PasswordLab().mainloop()
