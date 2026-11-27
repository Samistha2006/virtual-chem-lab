"""
ChemLab – Chemical Equation Balancer
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

from utils.theme import *
from utils.chemistry_engine import balance_equation, parse_equation_side
from utils.storage import log_experiment
from utils.animations import ReactionCanvas

EXAMPLES = [
    "H2 + O2 -> H2O",
    "Fe + O2 -> Fe2O3",
    "Al + HCl -> AlCl3 + H2",
    "Na + H2O -> NaOH + H2",
    "C3H8 + O2 -> CO2 + H2O",
    "NaOH + H2SO4 -> Na2SO4 + H2O",
    "Ca(OH)2 + H3PO4 -> Ca3(PO4)2 + H2O",
    "KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2",
    "CaCO3 -> CaO + CO2",
    "Zn + HCl -> ZnCl2 + H2",
]

_BF = (FONT_FAMILY, 11, "bold")
_NF = (FONT_FAMILY, 11)


class EquationBalancerPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="⚡  Chemical Equation Balancer",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Linear algebra (SVD) — no hardcoded answers",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=320)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                      border_color=BORDER, border_width=1, width=300)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(left, text="Enter Equation", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(14, 2))
        ctk.CTkLabel(left, text="Use '->' as the reaction arrow. No ionic charges.",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w", padx=12)

        self._eq_entry = ctk.CTkEntry(
            left, placeholder_text="e.g. H2 + O2 -> H2O",
            **ENTRY_STYLE, width=280, height=40, font=(FONT_FAMILY, 13))
        self._eq_entry.pack(padx=12, pady=4)
        self._eq_entry.bind("<Return>", lambda e: self._balance())

        ctk.CTkButton(left, text="⚡  Balance Equation",
                      command=self._balance,
                      **BTN_PRIMARY, font=_BF, height=36, width=280).pack(padx=12, pady=6)
        ctk.CTkButton(left, text="🔄  Clear",
                      command=self._clear,
                      **BTN_SECONDARY, font=_NF, height=36, width=280).pack(padx=12, pady=2)

        ctk.CTkFrame(left, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(left, text="Example Equations", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(4, 2))
        for ex in EXAMPLES:
            ctk.CTkButton(left, text=ex, width=280, height=28,
                          fg_color=BG_CARD2, hover_color=BG_HOVER,
                          text_color=TEXT_SECONDARY, font=(FONT_MONO, 9),
                          border_color=BORDER, border_width=1, corner_radius=6,
                          command=lambda eq=ex: self._load_example(eq)).pack(padx=12, pady=1)

        ctk.CTkFrame(left, fg_color=BORDER, height=1).pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(left, text="How It Works", font=FONT_H3,
                     text_color=ACCENT).pack(anchor="w", padx=12, pady=(4, 2))
        how = ctk.CTkTextbox(left, height=130, font=FONT_SMALL,
                             fg_color=BG_INPUT, text_color=TEXT_INPUT,
                             border_color=BORDER, border_width=1, corner_radius=6)
        how.pack(padx=12, pady=4, fill="x")
        how.insert("end",
            "1. Parse each compound into element counts.\n"
            "2. Build a matrix: rows=elements, cols=compounds.\n"
            "   Reactants +, products -.\n"
            "3. Find null-space vector via SVD.\n"
            "4. Convert to smallest positive integers.\n"
            "5. Verify atom balance on both sides.\n\n"
            "Works for most molecular equations.\n"
            "Does not handle ionic charges or redox half-reactions.")
        how.configure(state="disabled")

        self._right = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                             border_color=BORDER, border_width=1)
        self._right.grid(row=0, column=1, sticky="nsew")
        self._show_welcome()

    def _show_welcome(self):
        for w in self._right.winfo_children(): w.destroy()
        ctk.CTkLabel(self._right,
                     text="Enter an unbalanced equation and click 'Balance'.",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(pady=60)

    def _load_example(self, eq):
        self._eq_entry.delete(0, "end")
        self._eq_entry.insert(0, eq)
        self._balance()

    def _clear(self):
        self._eq_entry.delete(0, "end")
        self._show_welcome()

    def _balance(self):
        equation = self._eq_entry.get().strip()
        if not equation:
            messagebox.showerror("Input Error", "Please enter a chemical equation."); return
        try:
            balanced, r_coeffs, p_coeffs, element_counts = balance_equation(equation)
        except ValueError as e:
            self._show_error(str(e)); return
        except Exception as e:
            self._show_error(f"Unexpected error: {e}"); return

        for w in self._right.winfo_children(): w.destroy()
        p = self._right

        # Result banner
        rc = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=10,
                          border_color=ACCENT_GREEN, border_width=2)
        rc.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(rc, text="Balanced Equation",
                     font=(FONT_FAMILY, 11, "bold"), text_color=ACCENT_GREEN).pack(pady=(10, 2))
        ctk.CTkLabel(rc, text=balanced,
                     font=(FONT_MONO, 18, "bold"), text_color=ACCENT).pack(pady=4)

        # Determine reactants/products from original
        for arrow in ['->', '=', '=>']:
            if arrow in equation:
                lhs_str, rhs_str = equation.split(arrow, 1); break
        else:
            lhs_str, rhs_str = equation, ""
        reactants = parse_equation_side(lhs_str.strip())
        products  = parse_equation_side(rhs_str.strip())

        cr = ctk.CTkFrame(rc, fg_color="transparent"); cr.pack(pady=(4, 10))
        ctk.CTkLabel(cr, text="Reactants: ", font=FONT_BODY, text_color=TEXT_SECONDARY).pack(side="left")
        for i, (f, _) in enumerate(reactants):
            ctk.CTkLabel(cr, text=f"{r_coeffs[i]}{f}",
                         font=(FONT_MONO, 12, "bold"), text_color=ACCENT).pack(side="left", padx=4)
        ctk.CTkLabel(cr, text="  Products: ", font=FONT_BODY, text_color=TEXT_SECONDARY).pack(side="left")
        for i, (f, _) in enumerate(products):
            ctk.CTkLabel(cr, text=f"{p_coeffs[i]}{f}",
                         font=(FONT_MONO, 12, "bold"), text_color=ACCENT_GREEN).pack(side="left", padx=4)

        # Atom count table
        ctk.CTkLabel(p, text="Atom Count Verification",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
        table = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=8,
                             border_color=BORDER, border_width=1)
        table.pack(fill="x", padx=16, pady=4)
        hdr_row = ctk.CTkFrame(table, fg_color=BG_HOVER); hdr_row.pack(fill="x")
        for col_text, col_w in [("Element",120),("LHS (Reactants)",180),
                                  ("RHS (Products)",180),("Balanced?",120)]:
            ctk.CTkLabel(hdr_row, text=col_text, font=(FONT_FAMILY, 10, "bold"),
                         text_color=ACCENT, width=col_w, anchor="w").pack(side="left", padx=8, pady=6)

        for i, (el, lhs, rhs) in enumerate(element_counts):
            tbl_row = ctk.CTkFrame(table, fg_color=BG_CARD if i%2==0 else BG_CARD2)
            tbl_row.pack(fill="x")
            ok = (lhs == rhs)
            tick = "OK" if ok else "FAIL"
            tc   = ACCENT_GREEN if ok else ACCENT_RED
            for text, col_w, color in [(el,120,ACCENT),(str(lhs),180,TEXT_PRIMARY),
                                        (str(rhs),180,TEXT_PRIMARY),(tick,120,tc)]:
                ctk.CTkLabel(tbl_row, text=text, font=FONT_MONO_SM,
                             text_color=color, width=col_w, anchor="w").pack(side="left", padx=8, pady=5)

        note = ctk.CTkFrame(p, fg_color="#001A00", corner_radius=8,
                            border_color=ACCENT_GREEN, border_width=1)
        note.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(note,
                     text="Law of Conservation of Mass: atoms are neither created nor destroyed.\n"
                          "Atom count is equal on both sides of the balanced equation.",
                     font=FONT_SMALL, text_color=ACCENT_GREEN,
                     justify="left").pack(padx=12, pady=10)

        log_experiment("Equation Balancer", equation, {"equation": equation}, balanced)

        # ── Reaction animation ────────────────────────────────────────────
        ctk.CTkLabel(p, text="Reaction Animation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=4)
        rxn_card = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=10,
                                border_color=BORDER, border_width=1)
        rxn_card.pack(fill="x", padx=16, pady=(0, 16))

        # Build short labels for the animation
        r_labels = [f"{r_coeffs[i]}{f}" if r_coeffs[i] > 1 else f
                    for i, (f, _) in enumerate(reactants)]
        p_labels = [f"{p_coeffs[i]}{f}" if p_coeffs[i] > 1 else f
                    for i, (f, _) in enumerate(products)]

        rxn_c = ReactionCanvas(rxn_card,
                               reactants=r_labels[:3],
                               products=p_labels[:3],
                               bg=BG_CARD2, highlightthickness=0,
                               height=100)
        rxn_c.pack(fill="x", padx=8, pady=8)
        rxn_c.start()

        ctk.CTkLabel(rxn_card,
                     text="Animated simulation: molecules approach arrow, flash, then products appear.",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(padx=12, pady=(0, 8))

    def _show_error(self, msg):
        for w in self._right.winfo_children(): w.destroy()
        ctk.CTkLabel(self._right, text="Balancing Error",
                     font=FONT_H3, text_color=ACCENT_RED).pack(pady=(30, 8))
        ctk.CTkLabel(self._right, text=msg, font=FONT_BODY,
                     text_color=TEXT_SECONDARY, wraplength=500).pack(pady=4)
        ctk.CTkLabel(self._right,
                     text="Tip: Check element symbols are capitalised correctly,\n"
                          "and use '->' as the reaction arrow.",
                     font=FONT_SMALL, text_color=ACCENT_YELLOW).pack(pady=8)
