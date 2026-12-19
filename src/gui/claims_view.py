import tkinter as tk
from tkinter import ttk, messagebox

from services.claim_services import (
    create_claim,
    get_all_claims,
    process_next_claim,
    verify_claim,
    reject_claim,
    get_claim_by_history,
)


class ClaimsView(ttk.Frame):
    def __init__(self, parent, app=None):
        super().__init__(parent, padding=12)
        self.app = app

        form = ttk.Frame(self)
        form.pack(fill="x", pady=(0, 8))

        self.item_id_entry = ttk.Entry(form, width=14)
        self.user_id_entry = ttk.Entry(form, width=14)

        ttk.Label(form, text="Item ID").pack(side="left")
        self.item_id_entry.pack(side="left", padx=4)
        ttk.Label(form, text="User ID").pack(side="left")
        self.user_id_entry.pack(side="left", padx=4)
        ttk.Button(form, text="Create Claim", command=self.create_clicked).pack(side="left", padx=4)

        cols = ("claim_id", "item_id", "user_id", "status")
        self.table = ttk.Treeview(self, columns=cols, show="headings", height=11)
        for col in cols:
            self.table.heading(col, text=col.upper())
            self.table.column(col, width=150, anchor="w")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.show_history)

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=8)

        self.next_btn = ttk.Button(bar, text="Process Next (Queue)", command=self.next_clicked)
        self.next_btn.pack(side="left", padx=2)
        self.verify_btn = ttk.Button(bar, text="Verify", command=self.verify_clicked)
        self.verify_btn.pack(side="left", padx=2)
        self.reject_btn = ttk.Button(bar, text="Reject", command=self.reject_clicked)
        self.reject_btn.pack(side="left", padx=2)
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="right")

        ttk.Label(self, text="Claim History (LinkedList)").pack(anchor="w")
        self.history_box = tk.Listbox(self, height=6)
        self.history_box.pack(fill="x")

        self.refresh()

    def selected_claim_id(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showinfo("Info", "Select a claim first.")
            return None
        return int(self.table.item(sel[0], "values")[0])

    def create_clicked(self):
        try:
            item_id = int(self.item_id_entry.get().strip())
            user_id = int(self.user_id_entry.get().strip())
        except ValueError:
            messagebox.showwarning("Warning", "Enter valid numeric IDs.")
            return

        claim = create_claim(item_id, user_id)
        if claim is None:
            messagebox.showerror("Error", "Check item status (stored) and valid user ID.")
            return

        self.item_id_entry.delete(0, "end")
        self.user_id_entry.delete(0, "end")
        self.refresh()

    def next_clicked(self):
        claim = process_next_claim()
        if claim is None:
            messagebox.showinfo("Queue", "No pending claims in queue.")
            return
        self.refresh()

    def verify_clicked(self):
        claim_id = self.selected_claim_id()
        if claim_id and verify_claim(claim_id):
            self.refresh()
        elif claim_id:
            messagebox.showerror("Error", "Claim must be under_review and item stored.")

    def reject_clicked(self):
        claim_id = self.selected_claim_id()
        if claim_id and reject_claim(claim_id, reason="Rejected from GUI"):
            self.refresh()
        elif claim_id:
            messagebox.showerror("Error", "Claim must be under_review to reject.")

    def show_history(self, _event=None):
        self.history_box.delete(0, "end")
        sel = self.table.selection()
        if not sel:
            return
        claim_id = int(self.table.item(sel[0], "values")[0])
        events = get_claim_by_history(claim_id)
        for ev in events:
            line = f"{ev['timestamp']} | {ev['action']} | {ev['old_status']} -> {ev['new_status']}"
            self.history_box.insert("end", line)

    def refresh(self):
        claims = get_all_claims() or []
        self.table.delete(*self.table.get_children())
        for c in claims:
            self.table.insert("", "end", values=(c.claim_id, c.item_id, c.user_id, c.status))

        is_staff = True if self.app is None else self.app.current_role.get() == "staff"
        state = "normal" if is_staff else "disabled"
        self.next_btn.config(state=state)
        self.verify_btn.config(state=state)
        self.reject_btn.config(state=state)