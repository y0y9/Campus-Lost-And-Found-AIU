import tkinter as tk
from tkinter import ttk

from gui.dashboard import DashboardView
from gui.items_view import ItemsView
from gui.claims_view import ClaimsView
from gui.reports_view import ReportsView


class CampusLostAndFoundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AIU Campus Lost & Found")
        self.geometry("1080x680")
        self.minsize(920, 580)

        self.current_role = tk.StringVar(value="staff")

        self._build_header()
        self._build_tabs()

    def _build_header(self):
        header = ttk.Frame(self, padding=(12, 8))
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Campus Lost & Found System",
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left")

        role_box = ttk.Frame(header)
        role_box.pack(side="right")

        ttk.Label(role_box, text="Role:").pack(side="left", padx=(0, 6))
        role_combo = ttk.Combobox(
            role_box,
            textvariable=self.current_role,
            values=["student", "staff"],
            state="readonly",
            width=12,
        )
        role_combo.pack(side="left")
        role_combo.bind("<<ComboboxSelected>>", self._on_role_changed)

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.dashboard_view = DashboardView(self.notebook, app=self)
        self.items_view = ItemsView(self.notebook, app=self)
        self.claims_view = ClaimsView(self.notebook, app=self)
        self.reports_view = ReportsView(self.notebook, app=self)

        self.notebook.add(self.dashboard_view, text="Dashboard")
        self.notebook.add(self.items_view, text="Items")
        self.notebook.add(self.claims_view, text="Claims")
        self.notebook.add(self.reports_view, text="Reports & Sorting")

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def refresh_all(self):
        for view in (
            self.dashboard_view,
            self.items_view,
            self.claims_view,
            self.reports_view,
        ):
            if hasattr(view, "refresh"):
                view.refresh()

    def _on_tab_changed(self, _event=None):
        current_tab = self.notebook.nametowidget(self.notebook.select())
        if hasattr(current_tab, "refresh"):
            current_tab.refresh()

    def _on_role_changed(self, _event=None):
        self.refresh_all()