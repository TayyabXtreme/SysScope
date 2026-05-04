import tkinter as tk
from app.theme import COLORS, FONTS
from app.widgets.dashboard import DashboardTab
from app.widgets.process_list import ProcessListTab
from app.widgets.graphs import PerformanceGraphsTab


class SysScopeApp:

    REFRESH_MS = 1000

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SysScope — System Monitor")
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=COLORS["bg_dark"])

        self._set_icon()

        self.current_tab = None
        self.tab_buttons = {}
        self.tab_frames = {}

        self._build_sidebar()
        self._build_content_area()
        self._build_statusbar()

        self._create_tabs()
        self._switch_tab("dashboard")

        self._schedule_refresh()

    def _set_icon(self):
        try:
            self.root.iconbitmap(default="")
        except Exception:
            pass

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=COLORS["bg_card"], width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand_frame = tk.Frame(self.sidebar, bg=COLORS["bg_card"])
        brand_frame.pack(fill="x", padx=16, pady=(20, 6))

        tk.Label(
            brand_frame, text="◉", fg=COLORS["accent_blue"],
            bg=COLORS["bg_card"], font=("Segoe UI", 20),
        ).pack(side="left")
        tk.Label(
            brand_frame, text=" SysScope", fg=COLORS["text_primary"],
            bg=COLORS["bg_card"], font=("Segoe UI", 16, "bold"),
        ).pack(side="left")

        tk.Label(
            self.sidebar, text="System Monitor",
            fg=COLORS["text_muted"], bg=COLORS["bg_card"],
            font=FONTS["body_small"],
        ).pack(anchor="w", padx=20, pady=(0, 20))

        sep = tk.Frame(self.sidebar, bg=COLORS["border"], height=1)
        sep.pack(fill="x", padx=16, pady=(0, 12))

        self.nav_frame = tk.Frame(self.sidebar, bg=COLORS["bg_card"])
        self.nav_frame.pack(fill="x", padx=10)

        tk.Frame(self.sidebar, bg=COLORS["bg_card"]).pack(fill="both", expand=True)

        footer = tk.Label(
            self.sidebar, text="v1.0 — Python + Tkinter",
            fg=COLORS["text_muted"], bg=COLORS["bg_card"],
            font=("Segoe UI", 8),
        )
        footer.pack(side="bottom", pady=12)

    def _build_content_area(self):
        self.content = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.content.pack(side="left", fill="both", expand=True)

    def _build_statusbar(self):
        self.statusbar = tk.Frame(self.root, bg=COLORS["bg_card"], height=28)
        self.statusbar.pack(side="bottom", fill="x")
        self.statusbar.pack_propagate(False)

        self.status_label = tk.Label(
            self.statusbar, text="● Live", fg=COLORS["accent_green"],
            bg=COLORS["bg_card"], font=FONTS["body_small"],
        )
        self.status_label.pack(side="left", padx=12)

        self.refresh_label = tk.Label(
            self.statusbar, text=f"Refresh: {self.REFRESH_MS}ms",
            fg=COLORS["text_muted"], bg=COLORS["bg_card"],
            font=FONTS["body_small"],
        )
        self.refresh_label.pack(side="right", padx=12)

    def _add_nav_button(self, key, icon, label):
        btn_frame = tk.Frame(self.nav_frame, bg=COLORS["bg_card"], cursor="hand2")
        btn_frame.pack(fill="x", pady=2)

        indicator = tk.Frame(btn_frame, bg=COLORS["bg_card"], width=3)
        indicator.pack(side="left", fill="y")

        icon_lbl = tk.Label(
            btn_frame, text=icon, fg=COLORS["tab_inactive"],
            bg=COLORS["bg_card"], font=("Segoe UI", 13),
        )
        icon_lbl.pack(side="left", padx=(8, 6), pady=8)

        text_lbl = tk.Label(
            btn_frame, text=label, fg=COLORS["tab_inactive"],
            bg=COLORS["bg_card"], font=FONTS["tab"],
        )
        text_lbl.pack(side="left", pady=8)

        self.tab_buttons[key] = {
            "frame": btn_frame,
            "indicator": indicator,
            "icon": icon_lbl,
            "text": text_lbl,
        }

        for widget in (btn_frame, icon_lbl, text_lbl):
            widget.bind("<Button-1>", lambda e, k=key: self._switch_tab(k))
            widget.bind("<Enter>", lambda e, k=key: self._on_hover(k, True))
            widget.bind("<Leave>", lambda e, k=key: self._on_hover(k, False))

    def _on_hover(self, key, entering):
        if key == self.current_tab:
            return
        btn = self.tab_buttons[key]
        bg = COLORS["bg_card_hover"] if entering else COLORS["bg_card"]
        btn["frame"].configure(bg=bg)
        btn["icon"].configure(bg=bg)
        btn["text"].configure(bg=bg)

    def _switch_tab(self, key):
        if self.current_tab == key:
            return

        for k, btn in self.tab_buttons.items():
            active = k == key
            btn["indicator"].configure(bg=COLORS["tab_active"] if active else COLORS["bg_card"])
            btn["icon"].configure(fg=COLORS["tab_active"] if active else COLORS["tab_inactive"])
            btn["text"].configure(fg=COLORS["text_primary"] if active else COLORS["tab_inactive"])
            btn["frame"].configure(bg=COLORS["bg_card"])
            btn["icon"].configure(bg=COLORS["bg_card"])
            btn["text"].configure(bg=COLORS["bg_card"])

        for frame in self.tab_frames.values():
            frame.pack_forget()

        self.tab_frames[key].pack(in_=self.content, fill="both", expand=True)
        self.current_tab = key

    def _create_tabs(self):
        self._add_nav_button("dashboard", "⊞", "Dashboard")
        self._add_nav_button("processes", "☰", "Processes")
        self._add_nav_button("performance", "◔", "Performance")

        self.tab_frames["dashboard"] = DashboardTab(self.content)
        self.tab_frames["processes"] = ProcessListTab(self.content)
        self.tab_frames["performance"] = PerformanceGraphsTab(self.content)

    def _schedule_refresh(self):
        try:
            if self.current_tab and self.current_tab in self.tab_frames:
                self.tab_frames[self.current_tab].refresh()
        except Exception:
            pass
        self.root.after(self.REFRESH_MS, self._schedule_refresh)

    def run(self):
        self.root.mainloop()
