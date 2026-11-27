"""
ChemLab - Molar Mass Calculator
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import math

from utils.theme import *
from utils.chemistry_engine import calculate_molar_mass, ELEMENTS
from utils.storage import log_experiment
from utils.animations import AtomCanvas

EXAMPLES = ["H2O","CO2","H2SO4","NaCl","Ca(OH)2","C6H12O6",
            "NaHCO3","KMnO4","CaCO3","Al2(SO4)3"]

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class MolarMassPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="⚖️  Molar Mass Calculator",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Supports nested parentheses | IUPAC atomic masses",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=320)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1, width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(left, text="Enter Chemical Formula",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        self._formula_entry = ctk.CTkEntry(
            left, placeholder_text="e.g. H2O, Ca(OH)2, C6H12O6",
            **ENTRY_STYLE, width=280, height=40, font=(FONT_FAMILY, 14))
        self._formula_entry.pack(padx=12, pady=4)
        self._formula_entry.bind("<Return>", lambda e: self._calculate())

        ctk.CTkButton(left, text="⚖️  Calculate Molar Mass",
                      command=self._calculate,
                      **BTN_PRIMARY, font=_BF, height=36, width=280).pack(padx=12, pady=6)

        ctk.CTkFrame(left, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(left, text="Quick Examples", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(4, 2))
        for ex in EXAMPLES:
            ctk.CTkButton(left, text=ex, width=280, height=30,
                          fg_color=BG_CARD2, hover_color=BG_HOVER,
                          text_color=ACCENT, font=(FONT_MONO, 11),
                          border_color=BORDER, border_width=1, corner_radius=6,
                          command=lambda f=ex: self._load_example(f)).pack(padx=12, pady=2)

        ctk.CTkFrame(left, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(left, text="Syntax Guide", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(4, 2))
        guide_box = ctk.CTkTextbox(left, height=100, font=FONT_SMALL,
                                   fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                   border_color=BORDER, border_width=1, corner_radius=6)
        guide_box.pack(padx=12, pady=4, fill="x")
        guide_box.insert("end",
            "- Symbols are case-sensitive: Na not NA\n"
            "- Subscripts follow symbol: H2O\n"
            "- Groups in parentheses: Ca(OH)2\n"
            "- Nested groups: Al2(SO4)3\n"
            "- No spaces inside formula")
        guide_box.configure(state="disabled")

        right = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                       border_color=BORDER, border_width=1)
        right.grid(row=0, column=1, sticky="nsew")
        self._right = right
        self._show_welcome()

    def _show_welcome(self):
        for w in self._right.winfo_children(): w.destroy()
        ctk.CTkLabel(self._right,
                     text="Enter a formula and click 'Calculate'.",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(pady=60)

    def _load_example(self, formula):
        self._formula_entry.delete(0, "end")
        self._formula_entry.insert(0, formula)
        self._calculate()

    def _calculate(self):
        formula = self._formula_entry.get().strip()
        if not formula:
            messagebox.showerror("Input Error", "Please enter a chemical formula."); return
        try:
            total, breakdown = calculate_molar_mass(formula)
        except ValueError as e:
            messagebox.showerror("Formula Error", str(e)); return

        for w in self._right.winfo_children(): w.destroy()
        p = self._right

        # Result banner
        rc = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=10,
                          border_color=ACCENT, border_width=2)
        rc.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(rc, text=formula,
                     font=(FONT_MONO, 28, "bold"), text_color=ACCENT).pack(pady=(14, 2))
        ctk.CTkLabel(rc, text=f"Molar Mass = {total:.4f} g/mol",
                     font=(FONT_FAMILY, 20, "bold"), text_color=ACCENT_GREEN).pack(pady=2)
        ctk.CTkLabel(rc, text=f"approx {total:.2f} g/mol",
                     font=(FONT_FAMILY, 13), text_color=TEXT_SECONDARY).pack(pady=(0, 14))

        # Table
        ctk.CTkLabel(p, text="Element Breakdown",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
        table = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=8,
                             border_color=BORDER, border_width=1)
        table.pack(fill="x", padx=16, pady=4)

        hdr_row = ctk.CTkFrame(table, fg_color=BG_HOVER, corner_radius=0)
        hdr_row.pack(fill="x")
        for col_text, col_w in [("Symbol",100),("Element",140),("Count",70),
                                  ("At. Mass",150),("Contribution",160)]:
            ctk.CTkLabel(hdr_row, text=col_text, font=(FONT_FAMILY, 10, "bold"),
                         text_color=ACCENT, width=col_w, anchor="w").pack(side="left", padx=8, pady=6)

        clrs = [ACCENT, ACCENT_GREEN, ACCENT_YELLOW, ACCENT2, ACCENT_RED,
                ACCENT_PURPLE, "#FF69B4", "#00FF9C"]
        for i, (el, count, at_mass, contrib) in enumerate(breakdown):
            el_name = ELEMENTS[el]["name"]
            tbl_row = ctk.CTkFrame(table, fg_color=BG_CARD if i%2==0 else BG_CARD2)
            tbl_row.pack(fill="x")
            el_col = clrs[i % len(clrs)]
            for text, col_w, tc in [(el,100,el_col),(el_name,140,TEXT_PRIMARY),
                                     (str(count),70,TEXT_PRIMARY),
                                     (f"{at_mass:.4f}",150,TEXT_SECONDARY),
                                     (f"{contrib:.4f}",160,ACCENT_GREEN)]:
                ctk.CTkLabel(tbl_row, text=text, font=FONT_MONO_SM,
                             text_color=tc, width=col_w, anchor="w").pack(side="left", padx=8, pady=5)

        tot_row = ctk.CTkFrame(table, fg_color=BG_HOVER)
        tot_row.pack(fill="x")
        for text, col_w in [("TOTAL",100),("",140),("",70),("",150),(f"{total:.4f} g/mol",160)]:
            ctk.CTkLabel(tot_row, text=text, font=(FONT_FAMILY, 10, "bold"),
                         text_color=ACCENT if text=="TOTAL" else ACCENT_GREEN,
                         width=col_w, anchor="w").pack(side="left", padx=8, pady=6)

        # Steps
        ctk.CTkLabel(p, text="Step-by-Step Calculation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
        steps_box = ctk.CTkTextbox(p, height=200, font=FONT_MONO_SM,
                                   fg_color=BG_INPUT, text_color=TEXT_INPUT,
                                   border_color=BORDER, border_width=1, corner_radius=6)
        steps_box.pack(fill="x", padx=16, pady=4)
        txt = f"Molar Mass of {formula}\n{'='*50}\nFormula: M = sum(atomic mass x count)\n\n"
        for el, count, at_mass, contrib in breakdown:
            txt += f"  {el} ({ELEMENTS[el]['name']}): {count} x {at_mass:.4f} = {contrib:.4f} g/mol\n"
        txt += f"\n{'-'*50}\n  Total = {total:.4f} g/mol\n\nSource: IUPAC 2021 standard atomic weights\n"
        steps_box.insert("end", txt)
        steps_box.configure(state="disabled")

        log_experiment("Molar Mass Calculator", formula, {"formula": formula}, f"M={total:.4f} g/mol")

        # ── Atom visualisation ────────────────────────────────────────────
        ctk.CTkLabel(p, text="Atomic Structure Visualisation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
        atom_row = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=10,
                                border_color=BORDER, border_width=1)
        atom_row.pack(fill="x", padx=16, pady=(0, 16))

        atom_inner = ctk.CTkFrame(atom_row, fg_color="transparent")
        atom_inner.pack(padx=14, pady=12, fill="x")

        ctk.CTkLabel(atom_inner,
                     text="Electron orbit diagrams for elements in this formula:",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w")

        orb_row = tk.Frame(atom_inner, bg=BG_CARD2)
        orb_row.pack(fill="x", pady=8)

        # Show atoms for first 4 unique elements
        for i, (el, count, at_mass, contrib) in enumerate(breakdown[:4]):
            el_data   = ELEMENTS[el]
            at_num    = el_data["atomic_number"]
            num_electrons = min(at_num, 8)
            frame     = tk.Frame(orb_row, bg=BG_CARD2)
            frame.pack(side="left", padx=12)
            atom_c = AtomCanvas(frame, symbol=el,
                                num_electrons=num_electrons,
                                width=160, height=160, bg=BG_CARD2)
            atom_c.pack()
            atom_c.start()
            tk.Label(frame, text=f"{el}  ·  {el_data['name']}",
                     font=("Consolas", 9, "bold"),
                     fg=ACCENT, bg=BG_CARD2).pack()
            tk.Label(frame, text=f"Z={at_num}  |  {at_mass:.3f} g/mol",
                     font=("Consolas", 8),
                     fg=TEXT_SECONDARY, bg=BG_CARD2).pack()
