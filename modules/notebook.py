"""
ChemLab – Digital Laboratory Notebook
"""
import customtkinter as ctk
from tkinter import messagebox
import datetime

from utils.theme import *
from utils.storage import (save_notebook_entry, get_all_notebook_entries,
                           get_notebook_entry, delete_notebook_entry)

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class NotebookPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._current_id = None
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="📓  Digital Laboratory Notebook",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="All entries saved to SQLite database",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=260)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        list_card = ctk.CTkFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                 border_color=BORDER, border_width=1)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        list_card.rowconfigure(2, weight=1); list_card.columnconfigure(0, weight=1)

        ctk.CTkLabel(list_card, text="Experiment Entries",
                     font=FONT_H3, text_color=ACCENT).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 4))

        btns = ctk.CTkFrame(list_card, fg_color="transparent")
        btns.grid(row=1, column=0, sticky="ew", padx=10, pady=4)
        ctk.CTkButton(btns, text="+ New", command=self._new_entry,
                      fg_color=ACCENT, hover_color=ACCENT2, text_color=BG_DARK,
                      font=_BF, corner_radius=6, height=28, width=70).pack(side="left", padx=2)
        ctk.CTkButton(btns, text="Refresh", command=self._refresh_list,
                      **BTN_SECONDARY, font=_NF, height=28, width=90).pack(side="left", padx=2)

        self._list_scroll = ctk.CTkScrollableFrame(list_card, fg_color="transparent")
        self._list_scroll.grid(row=2, column=0, sticky="nsew", padx=4, pady=4)
        self._refresh_list()

        editor_scroll = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                               border_color=BORDER, border_width=1)
        editor_scroll.grid(row=0, column=1, sticky="nsew")
        self._build_editor(editor_scroll)

    def _build_editor(self, parent):
        toolbar = ctk.CTkFrame(parent, fg_color="transparent")
        toolbar.pack(fill="x", padx=16, pady=(10, 4))
        self._entry_title_lbl = ctk.CTkLabel(toolbar, text="New Entry",
                                             font=FONT_H3, text_color=ACCENT)
        self._entry_title_lbl.pack(side="left")
        ctk.CTkButton(toolbar, text="💾 Save", command=self._save,
                      **BTN_PRIMARY, font=_BF, height=32, width=100).pack(side="right", padx=4)
        ctk.CTkButton(toolbar, text="🗑 Delete", command=self._delete,
                      **BTN_DANGER, font=_BF, height=32, width=90).pack(side="right", padx=4)
        ctk.CTkButton(toolbar, text="Clear", command=self._new_entry,
                      **BTN_SECONDARY, font=_NF, height=32, width=80).pack(side="right", padx=4)

        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(fill="x", padx=16, pady=4)

        row1 = ctk.CTkFrame(parent, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=3)
        row1.columnconfigure(0, weight=3); row1.columnconfigure(1, weight=1)

        ctk.CTkLabel(row1, text="Experiment Title *", font=FONT_SMALL,
                     text_color=TEXT_SECONDARY).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row1, text="Date *", font=FONT_SMALL,
                     text_color=TEXT_SECONDARY).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self._f_title = ctk.CTkEntry(row1, placeholder_text="e.g. Acid-Base Titration",
                                     **ENTRY_STYLE, height=34, font=FONT_BODY)
        self._f_title.grid(row=1, column=0, sticky="ew", pady=2)
        self._f_date = ctk.CTkEntry(row1, placeholder_text="DD/MM/YYYY",
                                    **ENTRY_STYLE, height=34, font=FONT_BODY)
        self._f_date.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=2)
        self._f_date.insert(0, datetime.date.today().strftime("%d/%m/%Y"))

        fields = [
            ("Objective", "_f_objective", 70),
            ("Apparatus & Materials", "_f_apparatus", 70),
            ("Procedure / Simulation Steps", "_f_procedure", 100),
            ("Observations & Results", "_f_observations", 110),
            ("Calculations", "_f_calculations", 110),
            ("Conclusion", "_f_conclusion", 90),
        ]
        for label, attr, height in fields:
            ctk.CTkLabel(parent, text=label, font=(FONT_FAMILY, 10, "bold"),
                         text_color=ACCENT).pack(anchor="w", padx=16, pady=(6, 1))
            tb = ctk.CTkTextbox(parent, height=height, font=FONT_BODY,
                                fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                border_color=BORDER, border_width=1, corner_radius=6)
            tb.pack(fill="x", padx=16, pady=(0, 2))
            setattr(self, attr, tb)

    def _refresh_list(self):
        for w in self._list_scroll.winfo_children(): w.destroy()
        entries = get_all_notebook_entries()
        if not entries:
            ctk.CTkLabel(self._list_scroll,
                         text="No entries yet.\nClick '+ New' to start.",
                         font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(pady=20)
            return
        for entry in entries:
            card = ctk.CTkFrame(self._list_scroll, fg_color=BG_CARD2, corner_radius=6,
                                border_color=BORDER, border_width=1, cursor="hand2")
            card.pack(fill="x", padx=4, pady=2)
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=8, pady=6, fill="x")
            ctk.CTkLabel(inner, text=(entry["title"] or "Untitled")[:30],
                         font=(FONT_FAMILY, 10, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")
            ctk.CTkLabel(inner, text=entry.get("date", ""),
                         font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w")
            eid = entry["id"]
            for w in [card, inner] + inner.winfo_children():
                w.bind("<Button-1>", lambda e, _id=eid: self._load_entry(_id))

    def _load_entry(self, entry_id):
        entry = get_notebook_entry(entry_id)
        if not entry: return
        self._current_id = entry_id
        self._entry_title_lbl.configure(
            text=f"Entry #{entry_id}: {(entry.get('title',''))[:30]}")
        self._f_title.delete(0, "end"); self._f_title.insert(0, entry.get("title", ""))
        self._f_date.delete(0, "end");  self._f_date.insert(0, entry.get("date", ""))
        for attr, key in [("_f_objective","objective"),("_f_apparatus","apparatus"),
                          ("_f_procedure","procedure"),("_f_observations","observations"),
                          ("_f_calculations","calculations"),("_f_conclusion","conclusion")]:
            tb = getattr(self, attr)
            tb.delete("1.0", "end")
            tb.insert("end", entry.get(key, ""))

    def _save(self):
        title = self._f_title.get().strip()
        if not title:
            messagebox.showerror("Validation", "Experiment Title is required."); return
        date = self._f_date.get().strip()
        if not date:
            messagebox.showerror("Validation", "Date is required."); return
        data = {
            "id":           self._current_id,
            "title":        title,
            "date":         date,
            "objective":    self._f_objective.get("1.0", "end").strip(),
            "apparatus":    self._f_apparatus.get("1.0", "end").strip(),
            "procedure":    self._f_procedure.get("1.0", "end").strip(),
            "observations": self._f_observations.get("1.0", "end").strip(),
            "calculations": self._f_calculations.get("1.0", "end").strip(),
            "conclusion":   self._f_conclusion.get("1.0", "end").strip(),
        }
        new_id = save_notebook_entry(data)
        self._current_id = new_id
        self._entry_title_lbl.configure(text=f"Entry #{new_id}: {title[:30]}")
        messagebox.showinfo("Saved", f"Entry '{title}' saved.")
        self._refresh_list()

    def _delete(self):
        if not self._current_id:
            messagebox.showwarning("No Entry", "No entry selected."); return
        if messagebox.askyesno("Delete", "Delete this entry permanently?"):
            delete_notebook_entry(self._current_id)
            self._new_entry(); self._refresh_list()

    def _new_entry(self):
        self._current_id = None
        self._entry_title_lbl.configure(text="New Entry")
        self._f_title.delete(0, "end")
        self._f_date.delete(0, "end")
        self._f_date.insert(0, datetime.date.today().strftime("%d/%m/%Y"))
        for attr in ["_f_objective","_f_apparatus","_f_procedure",
                     "_f_observations","_f_calculations","_f_conclusion"]:
            getattr(self, attr).delete("1.0", "end")
