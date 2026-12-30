"""Desktop parking manager with active records and checkout receipt."""
from __future__ import annotations

import tkinter as tk
from datetime import datetime
from decimal import Decimal
from tkinter import messagebox, ttk

from parking import (DATA_FILE, ENTRY_FEE, ParkingError, ParkingLot,
                     duration_text, money, parse_datetime)
import theme as ui


class ParkingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        ui.setup(self, "DEV LAB | Parking Lab", "1150x720", (940, 660))
        self.lot = ParkingLot(DATA_FILE)
        self.register_plate = tk.StringVar()
        self.register_time = tk.StringVar()
        self.exit_plate = tk.StringVar()
        self.exit_time = tk.StringVar()
        self.active_count = tk.StringVar(value="0")
        self.session_count = tk.StringVar(value="0")
        self.session_total = Decimal("0")
        self.revenue = tk.StringVar(value="0.00")
        self.status = tk.StringVar(value="Ready — enter a plate to register a vehicle.")
        self.receipt_plate = tk.StringVar(value="No checkout yet")
        self.receipt_time = tk.StringVar(value="—")
        self.receipt_duration = tk.StringVar(value="—")
        self.receipt_entry_fee = tk.StringVar(value="—")
        self.receipt_hourly_fee = tk.StringVar(value="—")
        self.receipt_subtotal = tk.StringVar(value="—")
        self.receipt_discount = tk.StringVar(value="—")
        self.receipt_total = tk.StringVar(value="—")
        ui.header(self, "06", "Parking Manager", "Register entries, manage active vehicles, and calculate the checkout fee.")
        self._layout()
        self.refresh()

    def _layout(self):
        stats = tk.Frame(self, bg=ui.BG)
        stats.pack(fill="x", padx=25, pady=(0, 10))
        for index, (caption, var) in enumerate((
            ("ACTIVE VEHICLES", self.active_count),
            ("CHECKOUTS / SESSION", self.session_count),
            ("COLLECTED / SESSION", self.revenue),
        )):
            stats.grid_columnconfigure(index, weight=1, uniform="stats")
            ui.stat(stats, caption, var).grid(row=0, column=index, sticky="ew",
                                             padx=(0 if index == 0 else 6, 0 if index == 2 else 6))
        forms = tk.Frame(self, bg=ui.BG)
        forms.pack(fill="x", padx=25, pady=(0, 12))
        forms.grid_columnconfigure(0, weight=1, uniform="forms")
        forms.grid_columnconfigure(1, weight=1, uniform="forms")
        register = ui.panel(forms)
        register.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        checkout = ui.panel(forms)
        checkout.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self._form(register, "Register vehicle", self.register_plate, self.register_time,
                   "Entry date / time", "Register entry", self.register, True)
        self._form(checkout, "Vehicle checkout", self.exit_plate, self.exit_time,
                   "Exit date / time", "Calculate & remove", self.checkout, True)

        body = tk.Frame(self, bg=ui.BG)
        body.pack(fill="both", expand=True, padx=25, pady=(0, 9))
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)
        listpanel = ui.panel(body)
        listpanel.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        receipt = ui.panel(body)
        receipt.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        head = tk.Frame(listpanel, bg=ui.PANEL)
        head.pack(fill="x", padx=12, pady=(10, 4))
        ui.label(head, "Active vehicles", size=14, bold=True).pack(side="left")
        ui.label(head, "Select a row to check out", color=ui.MUTED, size=9).pack(side="right")
        tableframe = tk.Frame(listpanel, bg=ui.PANEL)
        tableframe.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        tableframe.grid_rowconfigure(0, weight=1)
        tableframe.grid_columnconfigure(0, weight=1)
        self.table = ttk.Treeview(tableframe, columns=("plate", "entry"),
                                  show="headings", selectmode="browse", style="Lab.Treeview")
        for key, text, dim in (("plate", "LICENSE PLATE", 155), ("entry", "ENTRY DATE / TIME", 190)):
            self.table.heading(key, text=text)
            self.table.column(key, width=dim, minwidth=dim//2, stretch=True, anchor="center")
        self.table.tag_configure("odd", background="#1D162B")
        scroll = ttk.Scrollbar(tableframe, orient="vertical", command=self.table.yview,
                               style="Lab.Vertical.TScrollbar")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        self.table.bind("<<TreeviewSelect>>", self.on_select)

        ui.label(receipt, "CHECKOUT RECEIPT", color=ui.LAVENDER, bold=True, size=9).pack(anchor="w", padx=14, pady=(11, 3))
        self.receipt_title = ui.label(receipt, variable=self.receipt_plate, size=15, bold=True, wraplength=300)
        self.receipt_title.pack(anchor="w", padx=14)
        ui.label(receipt, variable=self.receipt_time, color=ui.MUTED, size=9, justify="left").pack(anchor="w", padx=14, pady=(2, 4))
        for caption, var in (("Duration", self.receipt_duration),
                             ("Entry fee", self.receipt_entry_fee),
                             ("Time fee", self.receipt_hourly_fee),
                             ("Subtotal", self.receipt_subtotal),
                             ("Discount", self.receipt_discount)):
            line = tk.Frame(receipt, bg=ui.PANEL)
            line.pack(fill="x", padx=14, pady=1)
            ui.label(line, caption, color=ui.MUTED, size=9).pack(side="left")
            ui.label(line, variable=var, size=10, bold=True).pack(side="right")
        total = tk.Frame(receipt, bg=ui.INPUT)
        total.pack(fill="x", padx=12, pady=(6, 10))
        ui.label(total, "AMOUNT DUE / TOMAN", bg=ui.INPUT, size=9, color=ui.LAVENDER,
                 bold=True).pack(anchor="w", padx=10, pady=(6, 0))
        ui.label(total, variable=self.receipt_total, bg=ui.INPUT, color=ui.GREEN, size=20,
                 bold=True).pack(anchor="w", padx=10, pady=(0, 5))

        footer = tk.Frame(self, bg=ui.BG)
        footer.pack(fill="x", padx=26, pady=(0, 12))
        self.status_label = ui.label(footer, variable=self.status, bg=ui.BG, color=ui.MUTED,
                                     size=9, anchor="w", wraplength=740, justify="left")
        self.status_label.pack(fill="x", anchor="w")
        ui.label(footer, "20 Toman entry  •  10 Toman/hour, prorated  •  20% discount for stays over 8 hours",
                 bg=ui.BG, color=ui.LAVENDER, size=9, anchor="w").pack(fill="x", anchor="w", pady=(2, 0))

    def _form(self, parent, title, plate_var, time_var, time_caption, button_text, action, primary):
        ui.label(parent, title, size=15, bold=True).pack(anchor="w", padx=14, pady=(10, 6))
        row = tk.Frame(parent, bg=ui.PANEL)
        row.pack(fill="x", padx=11)
        row.grid_columnconfigure(0, weight=2)
        row.grid_columnconfigure(1, weight=3)
        plate_frame = tk.Frame(row, bg=ui.PANEL)
        plate_frame.grid(row=0, column=0, sticky="ew", padx=3)
        ui.label(plate_frame, "License plate", color=ui.MUTED, size=9).pack(anchor="w")
        plate = ui.entry(plate_frame, plate_var, width=12, font_size=11)
        plate.pack(fill="x", ipady=6, pady=(3, 0))
        plate.bind("<Return>", lambda _: action())
        time_frame = tk.Frame(row, bg=ui.PANEL)
        time_frame.grid(row=0, column=1, sticky="ew", padx=3)
        ui.label(time_frame, time_caption, color=ui.MUTED, size=9).pack(anchor="w")
        time_entry = ui.entry(time_frame, time_var, width=18, font_size=10)
        time_entry.pack(fill="x", ipady=7, pady=(3, 0))
        time_entry.bind("<Return>", lambda _: action())
        actions = tk.Frame(parent, bg=ui.PANEL)
        actions.pack(fill="x", padx=11, pady=(8, 10))
        ui.button(actions, "Now", lambda: time_var.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))).pack(side="left", padx=3)
        ui.button(actions, button_text, action, primary=primary).pack(side="right", padx=3)
        ui.label(actions, "Blank = now", color=ui.MUTED, size=8).pack(side="left", padx=2)

    def report(self, text, *, error=False):
        self.status.set(text)
        self.status_label.configure(fg=ui.RED if error else ui.GREEN)

    def refresh(self):
        self.table.delete(*self.table.get_children())
        for index, vehicle in enumerate(self.lot.active):
            self.table.insert("", "end", iid=str(index), values=(
                vehicle.plate, vehicle.entry.strftime("%Y-%m-%d %H:%M:%S")),
                tags=("odd" if index % 2 else "",))
        self.active_count.set(str(len(self.lot.active)))
        self.revenue.set(money(self.session_total))

    def on_select(self, _event):
        selected = self.table.selection()
        if selected:
            self.exit_plate.set(self.lot.active[int(selected[0])].plate)

    def register(self):
        try:
            item = self.lot.register(self.register_plate.get(), parse_datetime(self.register_time.get()))
        except (ParkingError, OSError) as exc:
            self.report(str(exc), error=True)
            return
        self.register_plate.set("")
        self.register_time.set("")
        self.refresh()
        self.report(f"Registered {item.plate} at {item.entry:%Y-%m-%d %H:%M:%S}.")

    def checkout(self):
        try:
            result = self.lot.checkout(self.exit_plate.get(), parse_datetime(self.exit_time.get()))
        except (ParkingError, OSError) as exc:
            self.report(str(exc), error=True)
            return
        self.session_total += result.total
        self.session_count.set(str(int(self.session_count.get())+1))
        self.exit_plate.set("")
        self.exit_time.set("")
        self.receipt_plate.set(result.plate)
        self.receipt_time.set(f"Entry: {result.entry:%Y-%m-%d %H:%M:%S}\nExit: {result.exit:%Y-%m-%d %H:%M:%S}")
        self.receipt_duration.set(duration_text(result.duration))
        self.receipt_entry_fee.set(money(ENTRY_FEE))
        self.receipt_hourly_fee.set(money(result.hourly_charge))
        self.receipt_subtotal.set(money(result.subtotal))
        self.receipt_discount.set(f"{result.discount_rate*100:.0f}%  /  -{money(result.discount)}")
        self.receipt_total.set(money(result.total))
        self.refresh()
        self.report(f"Checkout complete — {result.plate} removed from the active list.")


def main():
    try:
        ParkingApp().mainloop()
    except ParkingError as exc:
        # Keep a damaged data file; never silently overwrite it.
        messagebox.showerror("Parking data error", str(exc))


if __name__ == "__main__":
    main()
