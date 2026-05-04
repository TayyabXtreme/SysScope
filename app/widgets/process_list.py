import tkinter as tk
from tkinter import ttk, messagebox
from app.theme import COLORS, FONTS
from app.utils.system_info import get_processes, kill_process


class ProcessListTab(tk.Frame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_dark"], **kwargs)
        self.sort_by = "cpu"
        self.search_query = ""
        self._build_ui()

    def _build_ui(self):
        toolbar = tk.Frame(self, bg=COLORS["bg_dark"])
        toolbar.pack(fill="x", padx=24, pady=(16, 8))

        tk.Label(
            toolbar, text="Processes", fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"], font=FONTS["heading"],
        ).pack(side="left")

        right_toolbar = tk.Frame(toolbar, bg=COLORS["bg_dark"])
        right_toolbar.pack(side="right")

        self.kill_btn = tk.Button(
            right_toolbar, text="  ✕  Kill Process  ",
            bg=COLORS["kill_btn"], fg="#FFFFFF",
            font=FONTS["button"], relief="flat", cursor="hand2",
            activebackground=COLORS["kill_btn_hover"], activeforeground="#FFFFFF",
            command=self._kill_selected,
        )
        self.kill_btn.pack(side="right", padx=(10, 0))

        sort_frame = tk.Frame(right_toolbar, bg=COLORS["bg_dark"])
        sort_frame.pack(side="right", padx=(10, 0))

        tk.Label(
            sort_frame, text="Sort: ", fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"], font=FONTS["body_small"],
        ).pack(side="left")

        self.sort_var = tk.StringVar(value="cpu")
        for text, val in [("CPU", "cpu"), ("Memory", "memory"), ("Name", "name"), ("PID", "pid")]:
            rb = tk.Radiobutton(
                sort_frame, text=text, variable=self.sort_var, value=val,
                bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
                selectcolor=COLORS["bg_card"], activebackground=COLORS["bg_dark"],
                activeforeground=COLORS["accent_blue"], font=FONTS["body_small"],
                indicatoron=0, padx=10, pady=4, relief="flat",
                borderwidth=0, highlightthickness=0,
                command=self._on_sort_change,
            )
            rb.pack(side="left", padx=2)

        search_frame = tk.Frame(self, bg=COLORS["bg_dark"])
        search_frame.pack(fill="x", padx=24, pady=(0, 8))

        tk.Label(
            search_frame, text="🔍", bg=COLORS["bg_dark"],
            font=("Segoe UI", 12),
        ).pack(side="left", padx=(0, 6))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        search_entry = tk.Entry(
            search_frame, textvariable=self.search_var,
            bg=COLORS["bg_input"], fg=COLORS["text_primary"],
            insertbackground=COLORS["text_primary"],
            font=FONTS["body"], relief="flat", bd=0,
        )
        search_entry.pack(side="left", fill="x", expand=True, ipady=6)

        self.process_count_label = tk.Label(
            search_frame, text="0 processes",
            fg=COLORS["text_muted"], bg=COLORS["bg_dark"],
            font=FONTS["body_small"],
        )
        self.process_count_label.pack(side="right", padx=(10, 0))

        table_frame = tk.Frame(self, bg=COLORS["bg_card"])
        table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        style = ttk.Style()
        style.theme_use("default")

        style.configure("Process.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            fieldbackground=COLORS["bg_card"],
            font=FONTS["mono_small"],
            rowheight=30,
            borderwidth=0,
        )
        style.configure("Process.Treeview.Heading",
            background=COLORS["bg_dark"],
            foreground=COLORS["text_secondary"],
            font=FONTS["body_small"],
            borderwidth=0,
            relief="flat",
        )
        style.map("Process.Treeview",
            background=[("selected", COLORS["accent_blue_dark"])],
            foreground=[("selected", COLORS["accent_blue"])],
        )
        style.map("Process.Treeview.Heading",
            background=[("active", COLORS["bg_card_hover"])],
        )

        style.configure("Dark.Vertical.TScrollbar",
            background=COLORS["scrollbar_thumb"],
            troughcolor=COLORS["scrollbar_bg"],
            borderwidth=0,
            arrowsize=0,
        )

        columns = ("pid", "name", "cpu", "memory", "status")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            style="Process.Treeview", selectmode="browse",
        )

        self.tree.heading("pid", text="PID", command=lambda: self._sort_column("pid"))
        self.tree.heading("name", text="Process Name", command=lambda: self._sort_column("name"))
        self.tree.heading("cpu", text="CPU %", command=lambda: self._sort_column("cpu"))
        self.tree.heading("memory", text="Memory %", command=lambda: self._sort_column("memory"))
        self.tree.heading("status", text="Status")

        self.tree.column("pid", width=80, minwidth=60, anchor="center")
        self.tree.column("name", width=300, minwidth=200, anchor="w")
        self.tree.column("cpu", width=100, minwidth=80, anchor="center")
        self.tree.column("memory", width=100, minwidth=80, anchor="center")
        self.tree.column("status", width=100, minwidth=80, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview,
            style="Dark.Vertical.TScrollbar",
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("high_cpu", foreground=COLORS["accent_red"])
        self.tree.tag_configure("med_cpu", foreground=COLORS["accent_orange"])
        self.tree.tag_configure("normal", foreground=COLORS["text_primary"])

    def _on_sort_change(self):
        self.sort_by = self.sort_var.get()

    def _sort_column(self, col):
        self.sort_var.set(col)
        self.sort_by = col

    def _on_search_change(self, *args):
        self.search_query = self.search_var.get()

    def _kill_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a process to kill.")
            return

        item = self.tree.item(selected[0])
        pid = int(item["values"][0])
        name = item["values"][1]

        confirm = messagebox.askyesno(
            "Kill Process",
            f"Are you sure you want to kill:\n\n"
            f"PID: {pid}\nName: {name}",
        )
        if not confirm:
            return

        success, msg = kill_process(pid)
        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)

    def refresh(self):
        processes = get_processes(sort_by=self.sort_by, search_query=self.search_query)
        self.process_count_label.config(text=f"{len(processes)} processes")

        selected = self.tree.selection()
        selected_pid = None
        if selected:
            try:
                selected_pid = int(self.tree.item(selected[0])["values"][0])
            except (ValueError, IndexError):
                pass

        scroll_pos = self.tree.yview()

        self.tree.delete(*self.tree.get_children())

        reselect_id = None
        for proc in processes:
            if proc["cpu_percent"] > 50:
                tag = "high_cpu"
            elif proc["cpu_percent"] > 20:
                tag = "med_cpu"
            else:
                tag = "normal"

            iid = self.tree.insert("", "end", values=(
                proc["pid"],
                proc["name"],
                f"{proc['cpu_percent']:.1f}",
                f"{proc['memory_percent']:.1f}",
                proc["status"],
            ), tags=(tag,))

            if proc["pid"] == selected_pid:
                reselect_id = iid

        if reselect_id:
            self.tree.selection_set(reselect_id)
            self.tree.see(reselect_id)
        else:
            self.tree.yview_moveto(scroll_pos[0])
