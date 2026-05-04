import tkinter as tk
from app.theme import COLORS, FONTS
from app.widgets.gauge import CircularGauge, SystemCard
from app.utils.system_info import (
    get_cpu_percent, get_cpu_count, get_cpu_freq,
    get_ram_info, get_disk_info, get_network_info,
    get_boot_time, get_system_summary,
)


class DashboardTab(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_dark"], **kwargs)
        self._value_labels = {}
        self._build_ui()

    def _build_ui(self):
        gauges_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        gauges_frame.pack(fill="x", padx=24, pady=(20, 10))

        self.cpu_gauge = self._make_gauge_card(gauges_frame, "CPU", "accent_blue")
        self.ram_gauge = self._make_gauge_card(gauges_frame, "RAM", "accent_green")
        self.disk_gauge = self._make_gauge_card(gauges_frame, "DISK", "accent_orange")

        cards_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        cards_frame.pack(fill="both", expand=True, padx=24, pady=(10, 20))
        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)
        cards_frame.columnconfigure(2, weight=1)

        self._build_system_card(cards_frame)
        self._build_memory_card(cards_frame)
        self._build_network_card(cards_frame)

    def _make_gauge_card(self, parent, label, color_key):
        card = tk.Frame(parent, bg=COLORS["bg_card"], padx=2, pady=2)
        card.pack(side="left", expand=True, fill="both", padx=8)

        inner = tk.Frame(card, bg=COLORS["bg_card"])
        inner.pack(expand=True, pady=16)

        gauge = CircularGauge(inner, size=170, label=label, color_key=color_key)
        gauge.pack()

        return gauge

    def _build_system_card(self, parent):
        card = SystemCard(parent, title="System", icon_char="⚙", color_key="accent_blue")
        card.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        summary = get_system_summary()
        card.add_info_row("OS", f"{summary['platform']} {summary['platform_release']}")
        card.add_info_row("Host", summary['hostname'])
        card.add_info_row("Arch", summary['architecture'])
        card.add_info_row("CPU Cores", str(get_cpu_count()))
        card.add_info_row("Boot Time", get_boot_time())

    def _build_memory_card(self, parent):
        card = SystemCard(parent, title="Memory", icon_char="◈", color_key="accent_green")
        card.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        self._value_labels["ram_used"] = card.add_info_row("Used", "...")
        self._value_labels["ram_available"] = card.add_info_row("Available", "...")
        self._value_labels["ram_total"] = card.add_info_row("Total", "...")
        self._value_labels["cpu_freq"] = card.add_info_row("CPU Freq", "...")

    def _build_network_card(self, parent):
        card = SystemCard(parent, title="Network", icon_char="↕", color_key="accent_purple")
        card.grid(row=0, column=2, sticky="nsew", padx=8, pady=8)

        self._value_labels["net_sent"] = card.add_info_row("Sent", "...")
        self._value_labels["net_recv"] = card.add_info_row("Received", "...")

        disks = get_disk_info()
        if disks:
            d = disks[0]
            self._value_labels["disk_used"] = card.add_info_row("Disk Used", "...")
            self._value_labels["disk_free"] = card.add_info_row("Disk Free", "...")

    def refresh(self):
        cpu = get_cpu_percent()
        ram = get_ram_info()
        disks = get_disk_info()
        net = get_network_info()

        self.cpu_gauge.set_value(cpu)
        self.ram_gauge.set_value(ram["percent"])
        if disks:
            self.disk_gauge.set_value(disks[0]["percent"])

        self._value_labels["ram_used"].config(text=f"{ram['used_gb']:.1f} GB")
        self._value_labels["ram_available"].config(text=f"{ram['available_gb']:.1f} GB")
        self._value_labels["ram_total"].config(text=f"{ram['total_gb']:.1f} GB")

        freq = get_cpu_freq()
        self._value_labels["cpu_freq"].config(text=f"{freq:.0f} MHz")

        self._value_labels["net_sent"].config(text=f"{net['bytes_sent_mb']:.1f} MB")
        self._value_labels["net_recv"].config(text=f"{net['bytes_recv_mb']:.1f} MB")

        if disks and "disk_used" in self._value_labels:
            d = disks[0]
            self._value_labels["disk_used"].config(text=f"{d['used_gb']:.1f} GB")
            self._value_labels["disk_free"].config(text=f"{d['free_gb']:.1f} GB")
