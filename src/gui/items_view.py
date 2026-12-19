import tkinter as tk
from tkinter import ttk, messagebox

from services.user_service import ensure_user

from services.item_services import (
    add_item,
    get_all_items,
    update_item_status,
    delete_item,
)


class ItemsView(ttk.Frame):
    def __init__(self, parent, app=None):
        super().__init__(parent, padding=12)
        self.app = app

        form = ttk.Frame(self)
        form.pack(fill="x", pady=(0, 8))

        self.user_entry = ttk.Entry(form, width=12)
        self.desc_entry = ttk.Entry(form, width=26)
        self.cat_entry = ttk.Entry(form, width=14)
        self.loc_entry = ttk.Entry(form, width=16)

        ttk.Label(form, text="User").pack(side="left")
        self.user_entry.pack(side="left", padx=4)
        ttk.Label(form, text="Desc").pack(side="left")
        self.desc_entry.pack(side="left", padx=4)
        ttk.Label(form, text="Cat").pack(side="left")
        self.cat_entry.pack(side="left", padx=4)
        ttk.Label(form, text="Loc").pack(side="left")
        self.loc_entry.pack(side="left", padx=4)
        ttk.Button(form, text="Add", command=self.add_clicked).pack(side="left", padx=4)

        search_bar = ttk.Frame(self)
        search_bar.pack(fill="x", pady=(0, 8))

        self.search_entry = ttk.Entry(search_bar, width=30)
        self.search_entry.pack(side="left", padx=(0, 4))
        ttk.Button(search_bar, text="Search", command=self.refresh).pack(side="left", padx=2)
        ttk.Button(search_bar, text="Reset", command=self.reset_search).pack(side="left", padx=2)

        cols = ("id", "category", "status", "location", "description")
        self.table = ttk.Treeview(self, columns=cols, show="headings", height=15)
        for col in cols:
            self.table.heading(col, text=col.upper())
            self.table.column(col, width=150, anchor="w")
        self.table.column("description", width=360)
        self.table.pack(fill="both", expand=True)

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(8, 0))

        self.status_box = ttk.Combobox(
            bar, values=["stored", "claimed", "disposed"], state="readonly", width=15
        )
        self.status_box.set("claimed")
        self.status_box.pack(side="left", padx=(0, 4))

        self.update_btn = ttk.Button(bar, text="Update Status", command=self.update_clicked)
        self.update_btn.pack(side="left", padx=2)
        self.delete_btn = ttk.Button(bar, text="Delete", command=self.delete_clicked)
        self.delete_btn.pack(side="left", padx=2)

        self.refresh()

    def get_selected_id(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showinfo("Info", "Select a row first.")
            return None
        return int(self.table.item(sel[0], "values")[0])

    def add_clicked(self):
        uid_text = self.user_entry.get().strip()
        desc = self.desc_entry.get().strip()
        cat = self.cat_entry.get().strip()
        loc = self.loc_entry.get().strip()
        if not uid_text or not desc or not cat or not loc:
            messagebox.showwarning("Warning", "Fill all fields.")
            return
        try:
            uid = int(uid_text)
        except ValueError:
            messagebox.showwarning("Warning", "User ID must be numeric.")
            return

        try:
            user = ensure_user(uid)
            if user is None:
                messagebox.showerror("Error", "ensure_user returned None.")
                return

            item = add_item(description=desc, category=cat, location_found=loc)
            if item is None:
                messagebox.showerror("Error", "add_item returned None.")
                return
        except Exception as e:
            messagebox.showerror("Exception", f"{type(e).__name__}: {e}")
            return

        self.user_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.cat_entry.delete(0, "end")
        self.loc_entry.delete(0, "end")
        self.refresh()

    def update_clicked(self):
        item_id = self.get_selected_id()
        if not item_id:
            return
        if update_item_status(item_id, self.status_box.get()):
            self.refresh()
        else:
            messagebox.showerror("Error", "Failed to update status.")

    def delete_clicked(self):
        item_id = self.get_selected_id()
        if item_id and delete_item(item_id):
            self.refresh()

    def reset_search(self):
        self.search_entry.delete(0, "end")
        self.refresh()

    def refresh(self):
        key = self.search_entry.get().strip().casefold()
        items = get_all_items() or []
        if key:
            items = [
                i for i in items
                if key in str(i.description).casefold()
                or key in str(i.category).casefold()
                or key in str(i.location_found).casefold()
                or key == str(i.item_id)
            ]

        self.table.delete(*self.table.get_children())
        for item in items:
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

        is_staff = True if self.app is None else self.app.current_role.get() == "staff"
        state = "normal" if is_staff else "disabled"
        self.update_btn.config(state=state)
        self.delete_btn.config(state=state)