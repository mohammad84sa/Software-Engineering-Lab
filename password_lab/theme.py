"""DEV LAB desktop theme — reusable Tkinter components."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

BG = "#100D18"
PANEL = "#191324"
INPUT = "#221A31"
BORDER = "#392C4D"
ACCENT = "#8B5CF6"
LAVENDER = "#D2BAFF"
TEXT = "#F5F1FC"
MUTED = "#AEA0C5"
GREEN = "#70E3B2"
RED = "#FF899F"
AMBER = "#F7C77E"
FONT = "Segoe UI"


def setup(root: tk.Tk, title: str, geometry: str, minimum: tuple[int, int]) -> None:
    root.title(title)
    root.geometry(geometry)
    root.minsize(*minimum)
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Lab.Horizontal.TProgressbar", troughcolor=INPUT,
                    background=ACCENT, bordercolor=INPUT, lightcolor=ACCENT,
                    darkcolor=ACCENT, thickness=9)
    style.configure("Lab.Treeview", background=PANEL, fieldbackground=PANEL,
                    foreground=TEXT, rowheight=31, borderwidth=0, font=(FONT, 10))
    style.configure("Lab.Treeview.Heading", background=INPUT, foreground=LAVENDER,
                    padding=(8, 8), relief="flat", font=(FONT, 9, "bold"))
    style.map("Lab.Treeview", background=[("selected", "#5A3D91")],
              foreground=[("selected", TEXT)])
    style.configure("Lab.Vertical.TScrollbar", troughcolor=PANEL,
                    background=INPUT, arrowcolor=MUTED, bordercolor=PANEL)
    style.configure("Lab.Horizontal.TScrollbar", troughcolor=PANEL,
                    background=INPUT, arrowcolor=MUTED, bordercolor=PANEL)


def label(parent, text="", *, variable=None, color=TEXT, size=10, bold=False,
          bg=PANEL, **kwargs):
    return tk.Label(parent, text=text, textvariable=variable, bg=bg, fg=color,
                    font=(FONT, size, "bold" if bold else "normal"), **kwargs)


def panel(parent, **kwargs):
    return tk.Frame(parent, bg=PANEL, highlightbackground=BORDER,
                    highlightthickness=1, **kwargs)


def button(parent, text, action, *, primary=False, danger=False, **kwargs):
    normal = ACCENT if primary else ("#462638" if danger else INPUT)
    hover = "#A078FF" if primary else ("#673448" if danger else "#3A2D50")
    widget = tk.Button(parent, text=text, command=action, bg=normal, fg=TEXT,
                       activebackground=hover, activeforeground=TEXT,
                       disabledforeground="#756783", relief="flat", borderwidth=0,
                       highlightthickness=1, highlightbackground=normal,
                       highlightcolor=LAVENDER, padx=15, pady=10,
                       cursor="hand2", font=(FONT, 10, "bold"), **kwargs)
    def color_on_hover(_event, color):
        if str(widget["state"]) != "disabled":
            widget.configure(bg=color)
    widget.bind("<Enter>", lambda event: color_on_hover(event, hover))
    widget.bind("<Leave>", lambda event: color_on_hover(event, normal))
    return widget


def entry(parent, variable, *, width=20, show="", font_size=12):
    widget = tk.Entry(parent, textvariable=variable, bg=INPUT, fg=TEXT,
                      insertbackground=TEXT, selectbackground="#62418F",
                      selectforeground=TEXT, relief="flat", bd=0, width=width,
                      font=(FONT, font_size), show=show, highlightthickness=1,
                      highlightbackground=BORDER, highlightcolor=ACCENT)
    return widget


def header(root, exercise: str, title: str, subtitle: str) -> tk.Frame:
    """Compact shared title bar; reserve most of the window for the task."""
    frame = tk.Frame(root, bg=BG)
    frame.pack(fill="x", padx=25, pady=(18, 13))
    label(frame, "DV", color="white", bg=ACCENT, size=14, bold=True,
          width=3, height=2).pack(side="left", padx=(0, 12))
    brand = tk.Frame(frame, bg=BG)
    brand.pack(side="right", padx=(10, 0))
    label(brand, "DEV LAB", bg=BG, size=12, bold=True).pack(anchor="e")
    label(brand, f"Exercise {exercise}", bg=BG, color=MUTED, size=9).pack(anchor="e")
    titles = tk.Frame(frame, bg=BG)
    titles.pack(side="left", fill="x", expand=True)
    label(titles, title, bg=BG, size=23, bold=True, anchor="w").pack(fill="x")
    subtitle_label = label(titles, subtitle, bg=BG, color=MUTED, size=10,
                           anchor="w", justify="left", wraplength=650)
    subtitle_label.pack(fill="x", pady=(1, 0))
    titles.bind("<Configure>", lambda event: subtitle_label.configure(
        wraplength=max(200, event.width-6)))
    return frame


def stat(parent, caption: str, variable: tk.StringVar):
    card = panel(parent)
    label(card, caption, color=MUTED, size=9, bold=True).pack(anchor="w", padx=14, pady=(10, 0))
    label(card, variable=variable, size=22, bold=True).pack(anchor="w", padx=14, pady=(0, 10))
    return card
