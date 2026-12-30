"""Dark-violet desktop packet monitor. Launch from terminal: python app.py."""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from collections import Counter
from tkinter import filedialog, messagebox, ttk

from network import (PACKET_LIMIT, Interface, PacketInfo, capture_packets,
                     demo_packets, export_csv, list_interfaces)

BG = "#100D18"
PANEL = "#191324"
INPUT = "#221A31"
BORDER = "#392C4D"
ACCENT = "#8B5CF6"
LAVENDER = "#D2BAFF"
TEXT = "#F5F1FC"
MUTED = "#AEA0C5"
GREEN = "#70E3B2"
FONT = "Segoe UI"


class PacketMonitor(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("DEV LAB | Network Packet Monitor")
        self.geometry("1200x720")
        self.minsize(1000, 670)
        self.configure(bg=BG)
        self.interfaces: list[Interface] = []
        self.packets: list[PacketInfo] = []
        self.protocols: Counter[str] = Counter()
        self.byte_count = 0
        self.mode = "live"
        self.running = False
        self.loading = False
        self.stop_event = threading.Event()
        self.events: queue.Queue = queue.Queue()
        self.selected = tk.StringVar()
        self.interface_detail = tk.StringVar(value="Discovering network interfaces…")
        self.status = tk.StringVar(value="Initializing")
        self.progress = tk.DoubleVar(value=0)
        self.count_label = tk.StringVar(value="0 / 100")
        self.total_bytes = tk.StringVar(value="0 B")
        self.protocol_count = tk.StringVar(value="0")
        self.mode_label = tk.StringVar(value="LIVE CAPTURE")
        self.selection_detail = tk.StringVar(value="Select a packet in the table to inspect its metadata.")
        self._styles()
        self._layout()
        self._set_controls()
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.after(40, self._drain_events)
        self.refresh_interfaces()

    def _styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Monitor.Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, rowheight=29, borderwidth=0,
                        font=(FONT, 10))
        style.configure("Monitor.Treeview.Heading", background=INPUT, foreground=LAVENDER,
                        padding=(7, 9), relief="flat", font=(FONT, 9, "bold"))
        style.map("Monitor.Treeview", background=[("selected", "#5A3D91")],
                  foreground=[("selected", "#FFFFFF")])
        style.map("Monitor.Treeview.Heading", background=[("active", "#36274C")])
        style.configure("Monitor.TCombobox", fieldbackground=INPUT, background=INPUT,
                        foreground=TEXT, arrowcolor=LAVENDER, bordercolor=BORDER,
                        padding=8, font=(FONT, 10))
        style.map("Monitor.TCombobox", fieldbackground=[("readonly", INPUT)],
                  foreground=[("readonly", TEXT)], selectbackground=[("readonly", INPUT)],
                  selectforeground=[("readonly", TEXT)])
        self.option_add("*TCombobox*Listbox.background", INPUT)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", "#5A3D91")
        style.configure("Monitor.Horizontal.TProgressbar", troughcolor=INPUT,
                        background=ACCENT, bordercolor=INPUT, lightcolor=ACCENT,
                        darkcolor=ACCENT, thickness=8)
        style.configure("Monitor.Vertical.TScrollbar", troughcolor=PANEL,
                        background=INPUT, arrowcolor=MUTED, bordercolor=PANEL)
        style.configure("Monitor.Horizontal.TScrollbar", troughcolor=PANEL,
                        background=INPUT, arrowcolor=MUTED, bordercolor=PANEL)

    def label(self, parent, text="", *, variable=None, color=TEXT, size=10,
              bold=False, bg=PANEL, **kwargs):
        return tk.Label(parent, text=text, textvariable=variable, bg=bg, fg=color,
                        font=(FONT, size, "bold" if bold else "normal"), **kwargs)

    def button(self, parent, title, action, *, primary=False):
        base = ACCENT if primary else INPUT
        hover = "#A078FF" if primary else "#3A2D50"
        widget = tk.Button(parent, text=title, command=action, bg=base, fg=TEXT,
                           activebackground=hover, activeforeground=TEXT,
                           disabledforeground="#786A8B", relief="flat", borderwidth=0,
                           padx=15, pady=10, font=(FONT, 10, "bold"), cursor="hand2")
        def highlight(_event, color):
            if str(widget["state"]) != "disabled":
                widget.configure(bg=color)
        widget.bind("<Enter>", lambda event: highlight(event, hover))
        widget.bind("<Leave>", lambda event: highlight(event, base))
        return widget

    @staticmethod
    def panel(parent):
        return tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)

    def _layout(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=26, pady=(20, 12))
        tk.Label(header, text="DV", bg=ACCENT, fg="#FFFFFF", font=(FONT, 15, "bold"),
                 width=3, height=2).pack(side="left", padx=(0, 12))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        self.label(brand, "DEV LAB", bg=BG, size=14, bold=True).pack(anchor="w")
        self.label(brand, "Software Engineering Lab  /  Exercise 02",
                   bg=BG, color=MUTED, size=9).pack(anchor="w")
        self.label(header, variable=self.mode_label, bg=BG, color=LAVENDER,
                   size=10, bold=True).pack(side="right")

        title = tk.Frame(self, bg=BG)
        title.pack(fill="x", padx=28, pady=(0, 14))
        self.label(title, "Network Packet Monitor", bg=BG, size=25, bold=True).pack(anchor="w")
        self.label(title, "Select an interface and inspect 100 observed network packets.",
                   bg=BG, color=MUTED, size=10).pack(anchor="w", pady=(1, 0))

        controls = self.panel(self)
        controls.pack(fill="x", padx=26, pady=(0, 12))
        controls.grid_columnconfigure(0, weight=1)
        selector = tk.Frame(controls, bg=PANEL)
        selector.grid(row=0, column=0, sticky="ew", padx=14, pady=11)
        self.label(selector, "NETWORK INTERFACE", color=LAVENDER, size=9,
                   bold=True).pack(anchor="w")
        self.adapter = ttk.Combobox(selector, state="readonly", textvariable=self.selected,
                                    style="Monitor.TCombobox", width=28)
        self.adapter.pack(fill="x", pady=(5, 3))
        self.adapter.bind("<<ComboboxSelected>>", self._on_interface)
        self.label(selector, variable=self.interface_detail, color=MUTED,
                   size=9, anchor="w", wraplength=480, justify="left").pack(fill="x")
        actions = tk.Frame(controls, bg=PANEL)
        actions.grid(row=0, column=1, sticky="e", padx=12, pady=12)
        self.refresh_button = self.button(actions, "Refresh", self.refresh_interfaces)
        self.start_button = self.button(actions, "Start capture", self.start_live, primary=True)
        self.stop_button = self.button(actions, "Stop", self.stop_capture)
        self.demo_button = self.button(actions, "Demo", self.start_demo)
        self.export_button = self.button(actions, "Export CSV", self.export)
        for widget in (self.refresh_button, self.start_button, self.stop_button,
                       self.demo_button, self.export_button):
            widget.pack(side="left", padx=3)

        metrics = tk.Frame(self, bg=BG)
        metrics.pack(fill="x", padx=26, pady=(0, 13))
        for column, (name, variable) in enumerate((
            ("PACKETS CAPTURED", self.count_label),
            ("CAPTURED SIZE", self.total_bytes),
            ("PROTOCOL TYPES", self.protocol_count),
        )):
            metrics.grid_columnconfigure(column, weight=1, uniform="metrics")
            card = self.panel(metrics)
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6,
                                                              0 if column == 2 else 6))
            self.label(card, name, size=9, color=MUTED, bold=True).pack(anchor="w", padx=14, pady=(10, 0))
            self.label(card, variable=variable, size=23, bold=True).pack(anchor="w", padx=14, pady=(1, 8))
            if column == 0:
                ttk.Progressbar(card, maximum=PACKET_LIMIT, variable=self.progress,
                                style="Monitor.Horizontal.TProgressbar").pack(fill="x", padx=14, pady=(0, 9))
            else:
                tk.Frame(card, bg=INPUT, height=8).pack(fill="x", padx=14, pady=(0, 9))

        table_panel = self.panel(self)
        table_panel.pack(fill="both", expand=True, padx=26, pady=(0, 12))
        self.label(table_panel, "Packet capture", size=13, bold=True).pack(anchor="w", padx=13, pady=(11, 6))
        table_frame = tk.Frame(table_panel, bg=PANEL)
        table_frame.pack(fill="both", expand=True, padx=11, pady=(0, 11))
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        self.table = ttk.Treeview(table_frame, show="headings", selectmode="browse",
                                  columns=("no", "time", "src", "dst", "proto", "sport", "dport", "size"),
                                  style="Monitor.Treeview")
        columns = (
            ("no", "#", 44, 40, False, "center"),
            ("time", "TIME", 105, 92, False, "center"),
            ("src", "SOURCE IP", 200, 125, True, "w"),
            ("dst", "DESTINATION IP", 200, 125, True, "w"),
            ("proto", "PROTOCOL", 92, 82, False, "center"),
            ("sport", "SRC PORT", 86, 74, False, "center"),
            ("dport", "DST PORT", 86, 74, False, "center"),
            ("size", "BYTES", 72, 60, False, "e"),
        )
        for key, name, width, minimum, stretch, anchor in columns:
            self.table.heading(key, text=name, anchor=anchor)
            self.table.column(key, width=width, minwidth=minimum, stretch=stretch, anchor=anchor)
        self.table.tag_configure("odd", background="#1D162B")
        self.table.tag_configure("even", background=PANEL)
        ybar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview,
                             style="Monitor.Vertical.TScrollbar")
        xbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.table.xview,
                             style="Monitor.Horizontal.TScrollbar")
        self.table.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        self.table.bind("<<TreeviewSelect>>", self.inspect_selection)

        details = self.panel(self)
        details.pack(fill="x", padx=26, pady=(0, 9))
        self.label(details, "PACKET DETAILS", color=LAVENDER, size=9, bold=True).pack(anchor="w", padx=14, pady=(9, 2))
        self.detail_label = self.label(details, variable=self.selection_detail,
                                       size=9, anchor="w", justify="left", wraplength=1000)
        self.detail_label.pack(fill="x", padx=14, pady=(0, 9))
        details.bind("<Configure>", lambda event: self.detail_label.configure(wraplength=max(400, event.width - 30)))

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=28, pady=(0, 12))
        self.label(footer, "●", color=GREEN, bg=BG).pack(side="left")
        self.label(footer, variable=self.status, color=MUTED, bg=BG, size=9,
                   anchor="w").pack(side="left", padx=6, fill="x", expand=True)
        self.label(footer, "PYTHON / SCAPY", color=MUTED, bg=BG, size=8).pack(side="right")

    def _set_controls(self) -> None:
        busy = self.running or self.loading
        self.refresh_button.configure(state="disabled" if busy else "normal")
        self.adapter.configure(state="disabled" if busy or not self.interfaces else "readonly")
        self.start_button.configure(state="normal" if not busy and self.adapter.current() >= 0 else "disabled")
        self.stop_button.configure(state="normal" if self.running and not self.stop_event.is_set() else "disabled")
        self.demo_button.configure(state="disabled" if busy else "normal")
        self.export_button.configure(state="normal" if not busy and self.packets else "disabled")

    def refresh_interfaces(self) -> None:
        if self.running or self.loading:
            return
        self.loading = True
        self.status.set("Discovering adapters…")
        self._set_controls()
        def worker():
            try:
                self.events.put(("interfaces", list_interfaces()))
            except Exception as exc:
                self.events.put(("interface_error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def _on_interface(self, _event=None) -> None:
        index = self.adapter.current()
        if 0 <= index < len(self.interfaces):
            item = self.interfaces[index]
            self.interface_detail.set(f"{item.description}  |  IP: {item.ip}")
        self._set_controls()

    def _reset(self, mode: str) -> None:
        self.running = True
        self.mode = mode
        self.stop_event = threading.Event()
        self.packets.clear()
        self.protocols.clear()
        self.byte_count = 0
        self.table.delete(*self.table.get_children())
        self.selection_detail.set("Select a packet in the table to inspect its metadata.")
        self.mode_label.set("DEMO · SYNTHETIC DATA" if mode == "demo" else "LIVE CAPTURE")
        self._update_metrics()
        self._set_controls()

    def start_live(self) -> None:
        index = self.adapter.current()
        if self.running or self.loading or not 0 <= index < len(self.interfaces):
            return
        interface = self.interfaces[index]
        self._reset("live")
        self.status.set(f"Waiting for packets on {interface.name}…")
        stop = self.stop_event
        def worker():
            try:
                capture_packets(interface, lambda item: self.events.put(("packet", item)), stop)
                self.events.put(("finished", None))
            except Exception as exc:
                self.events.put(("capture_error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def start_demo(self) -> None:
        if self.running or self.loading:
            return
        self._reset("demo")
        self.status.set("Demo: displaying synthetic packets; no network access.")
        stop = self.stop_event
        def worker():
            for packet in demo_packets():
                if stop.wait(0.022):
                    break
                self.events.put(("packet", packet))
            self.events.put(("finished", None))
        threading.Thread(target=worker, daemon=True).start()

    def stop_capture(self) -> None:
        self.stop_event.set()
        self.status.set("Stopping capture…")
        self._set_controls()

    def _update_metrics(self) -> None:
        count = len(self.packets)
        self.count_label.set(f"{count} / {PACKET_LIMIT}")
        self.progress.set(count)
        self.total_bytes.set(f"{self.byte_count:,} B")
        self.protocol_count.set(str(len(self.protocols)))

    def _append(self, packet: PacketInfo) -> None:
        self.packets.append(packet)
        self.protocols[packet.protocol] += 1
        self.byte_count += packet.size_bytes
        self.table.insert("", "end", iid=str(packet.number), values=packet.display_row(),
                          tags=("odd" if packet.number % 2 else "even",))
        if not self.table.selection():
            self.table.yview_moveto(1)
        self._update_metrics()
        if not self.stop_event.is_set():
            prefix = "Demo" if self.mode == "demo" else "Live"
            self.status.set(f"{prefix}: {len(self.packets)} / {PACKET_LIMIT} packets")

    def _drain_events(self) -> None:
        # Worker threads never access Tk widgets. The main thread owns the UI.
        for _ in range(150):
            try:
                event, value = self.events.get_nowait()
            except queue.Empty:
                break
            if event == "interfaces":
                self.loading = False
                self.interfaces = value
                self.adapter.configure(values=[f"{i + 1}. {item.name} ({item.ip})"
                                               for i, item in enumerate(value)])
                if value:
                    self.adapter.current(0)
                    self._on_interface()
                    self.status.set(f"{len(value)} interface(s) discovered. Select one to start.")
                else:
                    self.selected.set("")
                    self.interface_detail.set("No interfaces found. Demo mode is available.")
                    self.status.set("No network interfaces found.")
                self._set_controls()
            elif event == "interface_error":
                self.loading = False
                self.interfaces = []
                self.adapter.configure(values=[])
                self.selected.set("")
                self.interface_detail.set("Capture unavailable. Install Scapy and Npcap; or use Demo.")
                self.status.set("Interface detection failed. See installation instructions in README.")
                self._set_controls()
                messagebox.showwarning("Network setup required", value, parent=self)
            elif event == "packet":
                self._append(value)
            elif event in ("finished", "capture_error"):
                self.running = False
                count = len(self.packets)
                prefix = "Demo" if self.mode == "demo" else "Live"
                if event == "capture_error":
                    self.status.set(f"Capture failed; {count} packets retained.")
                    messagebox.showerror("Capture error", value, parent=self)
                elif count == PACKET_LIMIT:
                    self.status.set(f"{prefix} complete — {count} packets. Export or inspect any row.")
                else:
                    self.status.set(f"{prefix} stopped — {count}/{PACKET_LIMIT} packets.")
                self._set_controls()
        self.after(40, self._drain_events)

    def inspect_selection(self, _event=None) -> None:
        chosen = self.table.selection()
        if not chosen:
            return
        packet = self.packets[int(chosen[0]) - 1]
        _, stamp, src, dst, proto, sport, dport, size = packet.display_row()
        self.selection_detail.set(
            f"#{packet.number}  |  {stamp}  |  {proto}  |  {size} bytes\n"
            f"Source: {src}   (port {sport})     →     Destination: {dst}   (port {dport})")

    def export(self) -> None:
        if self.running or not self.packets:
            return
        path = filedialog.asksaveasfilename(parent=self, title="Export packet metadata",
                                          defaultextension=".csv",
                                          initialfile=f"packets_{self.mode}.csv",
                                          filetypes=[("CSV file", "*.csv")])
        if path:
            try:
                export_csv(path, self.packets, mode=self.mode)
                self.status.set(f"Exported {len(self.packets)} {self.mode} packet records.")
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc), parent=self)

    def _close(self) -> None:
        self.stop_event.set()
        self.destroy()


if __name__ == "__main__":
    PacketMonitor().mainloop()
