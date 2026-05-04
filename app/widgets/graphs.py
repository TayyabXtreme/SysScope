import tkinter as tk
from collections import deque
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from app.theme import COLORS, FONTS
from app.utils.system_info import get_cpu_percent, get_ram_info


HISTORY_LEN = 60


class PerformanceGraphsTab(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_dark"], **kwargs)
        self.cpu_history = deque([0.0] * HISTORY_LEN, maxlen=HISTORY_LEN)
        self.ram_history = deque([0.0] * HISTORY_LEN, maxlen=HISTORY_LEN)
        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self, text="Performance", fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"], font=FONTS["heading"],
        ).pack(anchor="w", padx=24, pady=(16, 8))

        chart_frame = tk.Frame(self, bg=COLORS["bg_card"])
        chart_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        bg_color = COLORS["bg_card"]
        text_color = COLORS["text_secondary"]
        grid_color = COLORS["border"]

        self.fig = Figure(figsize=(10, 5), dpi=100, facecolor=bg_color)
        self.fig.subplots_adjust(hspace=0.35, left=0.08, right=0.95, top=0.92, bottom=0.08)

        self.ax_cpu = self.fig.add_subplot(2, 1, 1)
        self.ax_ram = self.fig.add_subplot(2, 1, 2)

        for ax, title, color in [
            (self.ax_cpu, "CPU Usage %", COLORS["accent_blue"]),
            (self.ax_ram, "RAM Usage %", COLORS["accent_green"]),
        ]:
            ax.set_facecolor(bg_color)
            ax.set_title(title, color=text_color, fontsize=11, fontweight="bold", pad=8)
            ax.set_ylim(0, 100)
            ax.set_xlim(0, HISTORY_LEN - 1)
            ax.tick_params(colors=text_color, labelsize=8)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["bottom"].set_color(grid_color)
            ax.spines["left"].set_color(grid_color)
            ax.grid(True, alpha=0.15, color=grid_color)
            ax.set_xticklabels([])

        x = list(range(HISTORY_LEN))
        self.cpu_line, = self.ax_cpu.plot(x, list(self.cpu_history), color=COLORS["accent_blue"], linewidth=2)
        self.cpu_fill = self.ax_cpu.fill_between(x, list(self.cpu_history), alpha=0.15, color=COLORS["accent_blue"])
        self.ram_line, = self.ax_ram.plot(x, list(self.ram_history), color=COLORS["accent_green"], linewidth=2)
        self.ram_fill = self.ax_ram.fill_between(x, list(self.ram_history), alpha=0.15, color=COLORS["accent_green"])

        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def refresh(self):
        cpu = get_cpu_percent()
        ram = get_ram_info()

        self.cpu_history.append(cpu)
        self.ram_history.append(ram["percent"])

        x = list(range(HISTORY_LEN))
        cpu_data = list(self.cpu_history)
        ram_data = list(self.ram_history)

        self.cpu_line.set_ydata(cpu_data)
        self.cpu_fill.remove()
        self.cpu_fill = self.ax_cpu.fill_between(x, cpu_data, alpha=0.15, color=COLORS["accent_blue"])

        self.ram_line.set_ydata(ram_data)
        self.ram_fill.remove()
        self.ram_fill = self.ax_ram.fill_between(x, ram_data, alpha=0.15, color=COLORS["accent_green"])

        self.ax_cpu.set_title(
            f"CPU Usage — {cpu:.1f}%",
            color=COLORS["text_secondary"], fontsize=11, fontweight="bold", pad=8,
        )
        self.ax_ram.set_title(
            f"RAM Usage — {ram['percent']:.1f}%",
            color=COLORS["text_secondary"], fontsize=11, fontweight="bold", pad=8,
        )

        self.canvas.draw_idle()
