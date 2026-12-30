"""Professional dark-purple desktop interface for Exercise 01.

Run with: python app.py
Uses only Python's standard library (Tkinter).
"""
from __future__ import annotations

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from main import ARRAY_SIZE, WINDOW_SIZE, generate_array, sliding_averages

BG = "#0D0A14"
SURFACE = "#171221"
SURFACE_2 = "#21192F"
SURFACE_3 = "#2A2040"
PURPLE = "#8B5CF6"
PURPLE_LIGHT = "#B99AFF"
TEXT = "#F5F1FC"
MUTED = "#A99BBE"
GREEN = "#6EE7B7"
LINE = "#382B4D"


class ArrayProcessorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Array Processor — DEV LAB")
        self.geometry("1240x850")
        self.minsize(1000, 700)
        self.configure(bg=BG)

        self.original: list[int] = []
        self.results: list[float] = []
        self.seed_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready — generate an array to start")

        self._setup_styles()
        self._build_layout()
        self.generate()

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Purple.Horizontal.TProgressbar",
            troughcolor=SURFACE_3,
            background=PURPLE,
            bordercolor=SURFACE_3,
            lightcolor=PURPLE,
            darkcolor=PURPLE,
        )

    def _label(self, parent, text, *, size=10, color=TEXT, weight="normal", bg=SURFACE):
        return tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=color,
            font=("Segoe UI", size, weight),
            anchor="w",
        )

    def _button(self, parent, text, command, *, primary=False):
        normal = PURPLE if primary else SURFACE_3
        hover = "#A178FF" if primary else "#3A2D50"
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=normal,
            fg=TEXT,
            activebackground=hover,
            activeforeground=TEXT,
            relief="flat",
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
        )
        button.bind("<Enter>", lambda _event: button.configure(bg=hover))
        button.bind("<Leave>", lambda _event: button.configure(bg=normal))
        return button

    def _panel(self, parent, title):
        frame = tk.Frame(parent, bg=SURFACE, highlightbackground=LINE, highlightthickness=1)
        heading = tk.Frame(frame, bg=SURFACE)
        heading.pack(fill="x", padx=15, pady=(13, 9))
        self._label(heading, title, size=9, color=PURPLE_LIGHT, weight="bold").pack(side="left")
        text = tk.Text(
            frame,
            bg="#100C18",
            fg=TEXT,
            insertbackground=TEXT,
            selectbackground="#594080",
            relief="flat",
            bd=0,
            wrap="none",
            font=("Cascadia Mono", 9),
            padx=13,
            pady=12,
            highlightthickness=0,
        )
        text.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        text.configure(state="disabled")
        frame.output = text
        return frame

    def _set_text(self, panel, content):
        panel.output.configure(state="normal")
        panel.output.delete("1.0", "end")
        panel.output.insert("1.0", content)
        panel.output.configure(state="disabled")

    def _build_layout(self):
        # Header
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 12))

        brand_icon = tk.Label(
            header, text="⌘", bg=PURPLE, fg="white",
            font=("Segoe UI", 20, "bold"), width=2, height=1
        )
        brand_icon.pack(side="left", padx=(0, 12))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        self._label(brand, "DEV LAB", size=15, weight="bold", bg=BG).pack(anchor="w")
        self._label(
            brand, "SOFTWARE ENGINEERING  /  PYTHON PROJECTS",
            size=8, color=MUTED, bg=BG
        ).pack(anchor="w")

        self._label(
            header, "●  APPLICATION ONLINE", size=9, color=GREEN, bg=BG, weight="bold"
        ).pack(side="right", pady=8)

        # Title
        intro = tk.Frame(self, bg=BG)
        intro.pack(fill="x", padx=30, pady=(9, 17))
        self._label(intro, "Array Processor", size=27, weight="bold", bg=BG).pack(anchor="w")
        self._label(
            intro, "EXERCISE 01     /     CONSECUTIVE THREE-ELEMENT AVERAGES",
            size=9, color=PURPLE_LIGHT, bg=BG, weight="bold"
        ).pack(anchor="w", pady=(4, 0))

        # KPI cards
        cards = tk.Frame(self, bg=BG)
        cards.pack(fill="x", padx=28, pady=(0, 16))
        for col in range(3):
            cards.grid_columnconfigure(col, weight=1, uniform="kpi")
        self.kpi_values = []
        for col, (caption, value, note) in enumerate([
            ("INPUT ARRAY", "100", "Random integers"),
            ("WINDOW LENGTH", "03", "Consecutive elements"),
            ("OUTPUT ARRAY", "98", "Calculated averages"),
        ]):
            card = tk.Frame(cards, bg=SURFACE, highlightbackground=LINE, highlightthickness=1)
            card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 7, 0 if col == 2 else 7))
            self._label(card, caption, size=8, color=MUTED, weight="bold").pack(anchor="w", padx=16, pady=(12, 1))
            value_label = self._label(card, value, size=24, weight="bold")
            value_label.pack(anchor="w", padx=16)
            self._label(card, note, size=8, color=MUTED).pack(anchor="w", padx=16, pady=(0, 12))
            self.kpi_values.append(value_label)

        # Controls
        controls = tk.Frame(self, bg=SURFACE, highlightbackground=LINE, highlightthickness=1)
        controls.pack(fill="x", padx=28, pady=(0, 16))
        seed_area = tk.Frame(controls, bg=SURFACE)
        seed_area.pack(side="left", padx=15, pady=12)
        self._label(seed_area, "RANDOM SEED (OPTIONAL)", size=8, color=MUTED, weight="bold").pack(anchor="w")
        seed_entry = tk.Entry(
            seed_area, textvariable=self.seed_var, width=17,
            bg=SURFACE_2, fg=TEXT, insertbackground=TEXT,
            relief="flat", font=("Cascadia Mono", 10)
        )
        seed_entry.pack(anchor="w", pady=(5, 0), ipady=7, ipadx=7)
        self._label(seed_area, "Use same seed to reproduce results", size=8, color=MUTED).pack(anchor="w", pady=(4, 0))

        buttons = tk.Frame(controls, bg=SURFACE)
        buttons.pack(side="right", padx=14, pady=18)
        self._button(buttons, "↻  Generate & Process", self.generate, primary=True).pack(side="left", padx=4)
        self._button(buttons, "⇩  Export CSV", self.export_csv).pack(side="left", padx=4)
        self._button(buttons, "Copy Results", self.copy_results).pack(side="left", padx=4)

        # Main data area
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=(0, 13))
        body.grid_columnconfigure(0, weight=1, uniform="data")
        body.grid_columnconfigure(1, weight=1, uniform="data")
        body.grid_rowconfigure(0, weight=1)
        self.input_panel = self._panel(body, "01  /  ORIGINAL ARRAY — 100 ELEMENTS")
        self.output_panel = self._panel(body, "02  /  RESULT ARRAY — 98 AVERAGES")
        self.input_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.output_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # Calculation inspector
        inspector = tk.Frame(self, bg=SURFACE, highlightbackground=LINE, highlightthickness=1)
        inspector.pack(fill="x", padx=28, pady=(0, 13))
        top = tk.Frame(inspector, bg=SURFACE)
        top.pack(fill="x", padx=14, pady=(10, 4))
        self._label(top, "LIVE CALCULATION INSPECTOR", size=8, color=PURPLE_LIGHT, weight="bold").pack(side="left")
        self._label(top, "FIRST THREE WINDOWS", size=8, color=MUTED).pack(side="right")
        self.inspector_text = self._label(
            inspector, "Generate data to inspect calculations.", size=9, color=TEXT
        )
        self.inspector_text.pack(anchor="w", padx=14, pady=(0, 11))

        # Footer
        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=30, pady=(0, 14))
        self.status_label = self._label(footer, "●", size=8, color=GREEN, bg=BG)
        self.status_label.pack(side="left")
        self.status_text = self._label(footer, self.status_var.get(), size=8, color=MUTED, bg=BG)
        self.status_text.pack(side="left", padx=(5, 0))
        self._label(
            footer, "PYTHON 3  •  TKINTER  •  STANDARD LIBRARY ONLY",
            size=8, color="#827493", bg=BG
        ).pack(side="right")

    def generate(self):
        raw_seed = self.seed_var.get().strip()
        if raw_seed:
            try:
                seed = int(raw_seed)
            except ValueError:
                messagebox.showerror("Invalid seed", "Seed must be a whole number.")
                return
        else:
            seed = None

        self.original = generate_array(ARRAY_SIZE, 1, 100, seed)
        self.results = sliding_averages(self.original, WINDOW_SIZE)

        input_lines = ["INDEX     VALUE", "─" * 24]
        input_lines.extend(f"{i:03d}       {value:3d}" for i, value in enumerate(self.original))
        self._set_text(self.input_panel, "\n".join(input_lines))

        result_lines = ["WINDOW   INDEXES       VALUES                 AVERAGE", "─" * 62]
        for i, average in enumerate(self.results):
            group = self.original[i:i + WINDOW_SIZE]
            result_lines.append(
                f"{i + 1:03d}      {i:03d}-{i + 2:03d}         "
                f"{group[0]:3d}, {group[1]:3d}, {group[2]:3d}             {average:7.2f}"
            )
        self._set_text(self.output_panel, "\n".join(result_lines))

        for label, value in zip(self.kpi_values, (len(self.original), f"{WINDOW_SIZE:02d}", len(self.results))):
            label.configure(text=str(value))

        details = []
        for i in range(3):
            group = self.original[i:i + WINDOW_SIZE]
            details.append(
                f"Window {i + 1}: ({group[0]} + {group[1]} + {group[2]}) ÷ 3 = {self.results[i]:.2f}"
            )
        self.inspector_text.configure(text="     •     ".join(details))

        seed_info = f"seed {seed}" if seed is not None else "random seed"
        self.status_var.set(f"Processed {len(self.original)} integers into {len(self.results)} sliding averages • {seed_info}")
        self.status_text.configure(text=self.status_var.get())

    def export_csv(self):
        if not self.original:
            messagebox.showwarning("No data", "Generate an array first.")
            return
        path = filedialog.asksaveasfilename(
            title="Export array analysis",
            defaultextension=".csv",
            initialfile="array_processor_results.csv",
            filetypes=[("CSV file", "*.csv")],
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["window_number", "start_index", "end_index", "first", "second", "third", "average"])
                for index, average in enumerate(self.results):
                    group = self.original[index:index + WINDOW_SIZE]
                    writer.writerow([index + 1, index, index + 2, *group, f"{average:.6f}"])
        except OSError as exc:
            messagebox.showerror("Export failed", f"Could not save CSV: {exc}")
            return
        messagebox.showinfo("Export complete", f"CSV saved successfully:\n{path}")

    def copy_results(self):
        if not self.original:
            return
        text = (
            f"Original array ({len(self.original)} values):\n{self.original}\n\n"
            f"Sliding averages ({len(self.results)} values):\n"
            f"{[round(value, 2) for value in self.results]}"
        )
        self.clipboard_clear()
        self.clipboard_append(text)
        self.status_var.set("Results copied to clipboard")
        self.status_text.configure(text=self.status_var.get())
        messagebox.showinfo("Copied", "Both arrays and the results were copied.")


if __name__ == "__main__":
    ArrayProcessorApp().mainloop()
