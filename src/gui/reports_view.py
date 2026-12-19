import tkinter as tk
from tkinter import ttk, messagebox

from services.missing_report_service import (
    create_missing_report,
    get_all_reports,
    update_report_status,
)
from services.item_services import get_all_items


class ReportsView(ttk.Frame):
    def __init__(self, parent, app=None):
        super().__init__(parent, padding=12)
        self.app = app

        form = ttk.Frame(self)
        form.pack(fill="x", pady=(0, 8))

        self.user_entry = ttk.Entry(form, width=10)
        self.desc_entry = ttk.Entry(form, width=22)
        self.cat_entry = ttk.Entry(form, width=12)
        self.loc_entry = ttk.Entry(form, width=14)
        self.details_entry = ttk.Entry(form, width=18)

        ttk.Label(form, text="User").pack(side="left")
        self.user_entry.pack(side="left", padx=2)
        ttk.Label(form, text="Desc").pack(side="left")
        self.desc_entry.pack(side="left", padx=2)
        ttk.Label(form, text="Cat").pack(side="left")
        self.cat_entry.pack(side="left", padx=2)
        ttk.Label(form, text="Loc").pack(side="left")
        self.loc_entry.pack(side="left", padx=2)
        ttk.Label(form, text="Details").pack(side="left")
        self.details_entry.pack(side="left", padx=2)
        ttk.Button(form, text="Report", command=self.add_clicked).pack(side="left", padx=4)

        sort_bar = ttk.Frame(self)
        sort_bar.pack(fill="x", pady=(0, 6))
        ttk.Label(sort_bar, text="Sort Unresolved (MergeSort):").pack(side="left")
        ttk.Button(sort_bar, text="By Date", command=lambda: self.refresh("date")).pack(side="left", padx=2)
        ttk.Button(sort_bar, text="By Category", command=lambda: self.refresh("category")).pack(side="left", padx=2)
        ttk.Button(sort_bar, text="Matches", command=self.show_matches).pack(side="left", padx=8)

        cols = ("report_id", "user_id", "category", "location_lost", "status", "description")
        self.table = ttk.Treeview(self, columns=cols, show="headings", height=13)
        for col in cols:
            self.table.heading(col, text=col.upper())
            self.table.column(col, width=130, anchor="w")
        self.table.column("description", width=260)
        self.table.pack(fill="both", expand=True)

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=8)
        self.status_box = ttk.Combobox(bar, values=["open", "matched", "closed"], state="readonly", width=12)
        self.status_box.set("matched")
        self.status_box.pack(side="left", padx=(0, 4))
        ttk.Button(bar, text="Update Report", command=self.update_clicked).pack(side="left")

        self.refresh()

    def selected_report_id(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showinfo("Info", "Select a report first.")
            return None
        return int(self.table.item(sel[0], "values")[0])

    def add_clicked(self):
        try:
            user_id = int(self.user_entry.get().strip())
        except ValueError:
            messagebox.showwarning("Warning", "Enter a valid numeric User ID.")
            return

        rep = create_missing_report(
            user_id=user_id,
            description=self.desc_entry.get().strip(),
            category=self.cat_entry.get().strip(),
            location_lost=self.loc_entry.get().strip(),
            identifying_details=self.details_entry.get().strip(),
        )
        if rep is None:
            messagebox.showerror("Error", "User does not exist or invalid data.")
            return

        self.user_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.cat_entry.delete(0, "end")
        self.loc_entry.delete(0, "end")
        self.details_entry.delete(0, "end")
        self.refresh()

    def update_clicked(self):
        rep_id = self.selected_report_id()
        if rep_id and update_report_status(rep_id, self.status_box.get()):
            self.refresh()

    def show_matches(self):
        rep_id = self.selected_report_id()
        if not rep_id:
            return
        reports = {r.report_id: r for r in (get_all_reports() or [])}
        rep = reports.get(rep_id)
        if not rep:
            return

        items = get_all_items() or []
        matches = [
            f"#{i.item_id} ({i.category}) - {i.description}"
            for i in items
            if i.status == "stored" and i.category.casefold() == rep.category.casefold()
        ]
        msg = "\n".join(matches) if matches else "No matching stored items."
        messagebox.showinfo("Possible Matches", msg)

    def refresh(self, sort_by=None):
        reports = get_all_reports() or []
        if sort_by == "date":
            reports = sorted(reports, key=lambda r: str(r.date_lost))
        elif sort_by == "category":
            reports = sorted(reports, key=lambda r: str(r.category).casefold())

        self.table.delete(*self.table.get_children())
        for r in reports:
            self.table.insert(
                "",
                "end",
                values=(r.report_id, r.user_id, r.category, r.location_lost, r.status, r.description),
            )