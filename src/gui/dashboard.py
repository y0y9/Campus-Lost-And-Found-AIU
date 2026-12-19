import tkinter as tk
from tkinter import ttk

from services.item_services import get_all_items
from services.claim_services import get_all_claims, claim_queue
from services.missing_report_service import get_all_reports


class DashboardView(ttk.Frame):
    def __init__(self, parent, app=None):
        super().__init__(parent, padding=12)
        self.app = app

        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Overview", font=("Segoe UI", 13, "bold")).pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="right")

        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=(0, 10))

        self.total_lbl = self._make_card(cards, "Total Items", 0)
        self.stored_lbl = self._make_card(cards, "Stored", 1)
        self.claimed_lbl = self._make_card(cards, "Claimed", 2)
        self.queue_lbl = self._make_card(cards, "Queue", 3)
        self.reports_lbl = self._make_card(cards, "Open Reports", 4)

        cols = ("id", "category", "status", "location", "description")
        self.table = ttk.Treeview(self, columns=cols, show="headings", height=14)
        for col in cols:
            self.table.heading(col, text=col.upper())
            self.table.column(col, width=150, anchor="w")
        self.table.column("description", width=360)
        self.table.pack(fill="both", expand=True)

        self.refresh()

    def _make_card(self, parent, title, col):
        box = ttk.Frame(parent, padding=8, relief="groove")
        box.grid(row=0, column=col, padx=4, sticky="ew")
        parent.columnconfigure(col, weight=1)
        ttk.Label(box, text=title).pack(anchor="w")
        lbl = ttk.Label(box, text="0", font=("Segoe UI", 16, "bold"))
        lbl.pack(anchor="w")
        return lbl

    def refresh(self):
        items = get_all_items() or []
        claims = get_all_claims() or []
        reports = get_all_reports() or []

        self.total_lbl.config(text=str(len(items)))
        self.stored_lbl.config(text=str(sum(1 for i in items if i.status == "stored")))
        self.claimed_lbl.config(text=str(sum(1 for i in items if i.status == "claimed")))
        self.reports_lbl.config(text=str(sum(1 for r in reports if r.status == "open")))

        q_size = claim_queue.size() if hasattr(claim_queue, "size") else len(
            [c for c in claims if c.status == "pending"]
        )
        self.queue_lbl.config(text=str(q_size))

        self.table.delete(*self.table.get_children())
        for item in items[-20:]:
            self.table.insert(
                "",
                "end",
                values=(
                    item.item_id,
                    item.category,
                    item.status,
                    item.location_found,
                    item.description,
                ),
            )