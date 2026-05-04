import tkinter as tk
import math
from app.theme import COLORS, FONTS


class CircularGauge(tk.Canvas):

    def __init__(self, parent, size=160, label="", color_key="accent_blue", **kwargs):
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=COLORS["bg_card"],
            highlightthickness=0,
            **kwargs,
        )
        self.size = size
        self.label = label
        self.color = COLORS[color_key]
        self.color_dark = COLORS.get(color_key + "_dark", COLORS["bg_card"])
        self.track_color = COLORS["gauge_track"]
        self.value = 0.0
        self.target_value = 0.0
        self._animate_id = None
        self._draw()

    def _draw(self):
        self.delete("all")
        cx, cy = self.size / 2, self.size / 2
        r_outer = self.size / 2 - 12
        r_inner = r_outer - 14
        line_width = 14

        self.create_oval(
            cx - r_outer, cy - r_outer,
            cx + r_outer, cy + r_outer,
            outline=self.track_color, width=line_width, style="arc",
            start=225, extent=-270,
        )

        if self.value > 0:
            extent = -(self.value / 100.0) * 270
            self.create_arc(
                cx - r_outer, cy - r_outer,
                cx + r_outer, cy + r_outer,
                outline=self.color, width=line_width, style="arc",
                start=225, extent=extent,
            )

        value_text = f"{self.value:.1f}%"
        self.create_text(
            cx, cy - 6,
            text=value_text,
            fill=COLORS["text_primary"],
            font=FONTS["gauge_value"],
        )
        self.create_text(
            cx, cy + 22,
            text=self.label,
            fill=COLORS["text_secondary"],
            font=FONTS["gauge_label"],
        )

    def set_value(self, value):
        self.target_value = min(max(value, 0), 100)
        self._animate_step()

    def _animate_step(self):
        if self._animate_id:
            self.after_cancel(self._animate_id)
            self._animate_id = None

        diff = self.target_value - self.value
        if abs(diff) < 0.3:
            self.value = self.target_value
            self._draw()
            return

        self.value += diff * 0.25
        self._draw()
        self._animate_id = self.after(30, self._animate_step)


class SystemCard(tk.Frame):

    def __init__(self, parent, title="", icon_char="●", color_key="accent_blue", **kwargs):
        super().__init__(parent, bg=COLORS["bg_card"], **kwargs)
        self.color = COLORS[color_key]

        header = tk.Frame(self, bg=COLORS["bg_card"])
        header.pack(fill="x", padx=16, pady=(14, 4))

        tk.Label(
            header, text=icon_char, fg=self.color,
            bg=COLORS["bg_card"], font=("Segoe UI", 14),
        ).pack(side="left")
        tk.Label(
            header, text=f"  {title}", fg=COLORS["text_primary"],
            bg=COLORS["bg_card"], font=FONTS["subheading"],
        ).pack(side="left")

        self.content_frame = tk.Frame(self, bg=COLORS["bg_card"])
        self.content_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    def add_info_row(self, label, value, value_color=None):
        row = tk.Frame(self.content_frame, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=2)

        tk.Label(
            row, text=label, fg=COLORS["text_secondary"],
            bg=COLORS["bg_card"], font=FONTS["body_small"], anchor="w",
        ).pack(side="left")

        val_label = tk.Label(
            row, text=value,
            fg=value_color or COLORS["text_primary"],
            bg=COLORS["bg_card"], font=FONTS["mono_small"], anchor="e",
        )
        val_label.pack(side="right")
        return val_label
