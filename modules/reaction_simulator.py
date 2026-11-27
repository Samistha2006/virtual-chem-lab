"""
ChemLab – Chemical Reaction Simulator
"""
import customtkinter as ctk
import tkinter as tk
import json
import os

from utils.theme import *
from utils.storage import log_experiment

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'reactions.json')

TYPE_COLORS = {
    "Combination":        ACCENT_GREEN,
    "Decomposition":      ACCENT_YELLOW,
    "Displacement":       ACCENT,
    "Double Displacement": ACCENT2,
    "Neutralisation":     "#FF69B4",
}
TYPE_ICONS = {
    "Combination":        "➕",
    "Decomposition":      "💥",
    "Displacement":       "🔄",
    "Double Displacement": "⇄",
    "Neutralisation":     "⚖️",
}


class ReactionSimulatorPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            self._reactions = json.load(f)
        self._selected = None
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="⚗️  Chemical Reaction Simulator",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="10 verified educational reactions",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=10)
        content.columnconfigure(0, weight=0, minsize=260)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # ── Reaction list ─────────────────────────────────────────────────
        list_card = ctk.CTkFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                 border_color=BORDER, border_width=1)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        list_card.rowconfigure(1, weight=1)
        list_card.columnconfigure(0, weight=1)

        ctk.CTkLabel(list_card, text="Select a Reaction",
                     font=FONT_H3, text_color=ACCENT).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 4))

        self._list_frame = ctk.CTkScrollableFrame(list_card, fg_color="transparent")
        self._list_frame.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)

        for rxn in self._reactions:
            self._make_reaction_card(self._list_frame, rxn)

        # ── Detail panel ──────────────────────────────────────────────────
        self._detail_panel = ctk.CTkScrollableFrame(content, fg_color=BG_CARD, corner_radius=CORNER,
                                                    border_color=BORDER, border_width=1)
        self._detail_panel.grid(row=0, column=1, sticky="nsew")
        self._show_placeholder()

    def _make_reaction_card(self, parent, rxn):
        tc = TYPE_COLORS.get(rxn['type'], ACCENT)
        ti = TYPE_ICONS.get(rxn['type'], "⚗")

        card = ctk.CTkFrame(parent, fg_color=BG_CARD2, corner_radius=8,
                            border_color=tc, border_width=1, cursor="hand2")
        card.pack(fill="x", padx=4, pady=3)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=10, pady=8, fill="x")

        head = ctk.CTkFrame(inner, fg_color="transparent")
        head.pack(fill="x")
        ctk.CTkLabel(head, text=ti, font=(FONT_FAMILY, 16), width=24).pack(side="left")
        ctk.CTkLabel(head, text=rxn['type'], font=FONT_SMALL,
                     text_color=tc).pack(side="left", padx=4)

        ctk.CTkLabel(inner, text=rxn['name'], font=(FONT_FAMILY, 10, "bold"),
                     text_color=TEXT_PRIMARY, wraplength=200, justify="left").pack(anchor="w")

        for w in [card, inner, head]:
            w.bind("<Button-1>", lambda e, r=rxn: self._show_reaction(r))
        for child in inner.winfo_children():
            child.bind("<Button-1>", lambda e, r=rxn: self._show_reaction(r))

    def _show_placeholder(self):
        for w in self._detail_panel.winfo_children():
            w.destroy()
        ctk.CTkLabel(self._detail_panel,
                     text="Select a reaction from the list to view details.",
                     font=FONT_BODY, text_color=TEXT_SECONDARY).pack(pady=60)

    def _show_reaction(self, rxn):
        self._selected = rxn
        p = self._detail_panel
        for w in p.winfo_children():
            w.destroy()

        tc = TYPE_COLORS.get(rxn['type'], ACCENT)
        ti = TYPE_ICONS.get(rxn['type'], "⚗")

        # Title
        title_row = ctk.CTkFrame(p, fg_color="transparent")
        title_row.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkLabel(title_row, text=ti, font=(FONT_FAMILY, 28)).pack(side="left")
        title_col = ctk.CTkFrame(title_row, fg_color="transparent")
        title_col.pack(side="left", padx=10)
        ctk.CTkLabel(title_col, text=rxn['name'], font=FONT_H2,
                     text_color=ACCENT, wraplength=500, justify="left").pack(anchor="w")
        type_badge = ctk.CTkLabel(title_col, text=f"  {rxn['type']}  ",
                                  font=(FONT_FAMILY, 10, "bold"), text_color=BG_DARK,
                                  fg_color=tc, corner_radius=4)
        type_badge.pack(anchor="w", pady=2)

        ctk.CTkFrame(p, fg_color=BORDER, height=1).pack(fill="x", padx=16, pady=4)

        # Equation card
        eq_card = ctk.CTkFrame(p, fg_color=BG_CARD2, corner_radius=8,
                               border_color=tc, border_width=2)
        eq_card.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(eq_card, text="Balanced Equation",
                     font=FONT_SMALL, text_color=TEXT_SECONDARY).pack(anchor="w", padx=12, pady=(10, 0))
        ctk.CTkLabel(eq_card, text=rxn['balanced_equation'],
                     font=(FONT_MONO, 16, "bold"), text_color=tc).pack(padx=12, pady=(2, 10))

        # Reactants / products row
        rp_row = ctk.CTkFrame(p, fg_color="transparent")
        rp_row.pack(fill="x", padx=16, pady=4)
        rp_row.columnconfigure((0, 1, 2), weight=1)

        def _rp_card(col, label, text, color):
            c = ctk.CTkFrame(rp_row, fg_color=BG_CARD2, corner_radius=8,
                             border_color=color, border_width=1)
            c.grid(row=0, column=col, padx=4, sticky="nsew")
            ctk.CTkLabel(c, text=label, font=FONT_SMALL, text_color=color).pack(pady=(8, 2))
            ctk.CTkLabel(c, text=text, font=(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_PRIMARY, wraplength=180).pack(padx=8, pady=(0, 8))

        _rp_card(0, "REACTANTS", rxn['reactants'],  ACCENT_RED)
        _rp_card(1, "→",         "Reaction",         TEXT_SECONDARY)
        _rp_card(2, "PRODUCTS",  rxn['products'],    ACCENT_GREEN)

        # Conditions & colour change
        self._info_row(p, "⚡  Conditions", rxn['conditions'], ACCENT_YELLOW)
        self._info_row(p, "🎨  Colour Change / Visual",
                       rxn.get('color_change', 'See observations'), ACCENT2)

        # Observations
        self._section(p, "👁  Observations", rxn['observations'], ACCENT)

        # Explanation
        self._section(p, "📖  Explanation (Simple Language)", rxn['explanation'], TEXT_PRIMARY)

        # Reaction type detail
        self._section(p, f"🔬  Reaction Type: {rxn['type']}", rxn['type_detail'], ACCENT2)

        # Safety
        safety_card = ctk.CTkFrame(p, fg_color="#1A1A00", corner_radius=8,
                                   border_color=ACCENT_YELLOW, border_width=1)
        safety_card.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(safety_card, text=rxn.get('safety', '⚠ Handle all chemicals carefully.'),
                     font=FONT_SMALL, text_color=ACCENT_YELLOW,
                     wraplength=600, justify="left").pack(padx=12, pady=10)

        # Visual animation placeholder
        self._build_visual(p, rxn)

        # Log
        log_experiment("Reaction Simulator", rxn['name'], {"type": rxn['type']}, rxn['balanced_equation'])

    def _info_row(self, parent, label, text, color):
        row = ctk.CTkFrame(parent, fg_color=BG_CARD2, corner_radius=6)
        row.pack(fill="x", padx=16, pady=3)
        ctk.CTkLabel(row, text=label, font=(FONT_FAMILY, 10, "bold"),
                     text_color=color, width=200, anchor="w").pack(side="left", padx=10, pady=6)
        ctk.CTkLabel(row, text=text, font=FONT_BODY, text_color=TEXT_PRIMARY,
                     wraplength=500, justify="left").pack(side="left", padx=4, pady=6)

    def _section(self, parent, title, text, color):
        ctk.CTkLabel(parent, text=title, font=FONT_H3, text_color=color).pack(
            anchor="w", padx=16, pady=(10, 2))
        box = ctk.CTkTextbox(parent, height=70, font=FONT_BODY,
                             fg_color=BG_INPUT, text_color=TEXT_INPUT,
                             border_color=BORDER, border_width=1, corner_radius=6)
        box.pack(fill="x", padx=16, pady=(0, 4))
        box.insert("end", text)
        box.configure(state="disabled")

    def _build_visual(self, parent, rxn):
        ctk.CTkLabel(parent, text="Schematic Representation",
                     font=FONT_H3, text_color=ACCENT).pack(anchor="w", padx=16, pady=(10, 2))

        canvas_card = ctk.CTkFrame(parent, fg_color=BG_CARD2, corner_radius=8,
                                   border_color=BORDER, border_width=1)
        canvas_card.pack(fill="x", padx=16, pady=(0, 16))

        c = tk.Canvas(canvas_card, height=120, bg=BG_CARD2, highlightthickness=0)
        c.pack(fill="x", padx=8, pady=8)
        c.update_idletasks()
        W = c.winfo_width() or 500

        rxn_type = rxn['type']
        tc = TYPE_COLORS.get(rxn_type, ACCENT)

        if rxn_type == "Combination":
            self._draw_combination(c, W, tc)
        elif rxn_type == "Decomposition":
            self._draw_decomposition(c, W, tc)
        elif rxn_type in ("Displacement", "Double Displacement"):
            self._draw_displacement(c, W, tc)
        elif rxn_type == "Neutralisation":
            self._draw_neutralisation(c, W, tc)
        else:
            self._draw_generic(c, W, tc)

    def _draw_combination(self, c, W, col):
        # A + B → AB
        cx = W // 2
        c.create_oval(cx-180, 30, cx-120, 90, fill="#003366", outline=col, width=2)
        c.create_text(cx-150, 60, text="A", fill=col, font=(FONT_FAMILY, 16, "bold"))
        c.create_text(cx-100, 60, text="+", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 16))
        c.create_oval(cx-80, 30, cx-20, 90, fill="#003366", outline=ACCENT_GREEN, width=2)
        c.create_text(cx-50, 60, text="B", fill=ACCENT_GREEN, font=(FONT_FAMILY, 16, "bold"))
        c.create_text(cx, 60, text="→", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 18, "bold"))
        c.create_oval(cx+20, 25, cx+100, 95, fill="#004488", outline=ACCENT_YELLOW, width=2)
        c.create_text(cx+60, 60, text="AB", fill=ACCENT_YELLOW, font=(FONT_FAMILY, 15, "bold"))

    def _draw_decomposition(self, c, W, col):
        cx = W // 2
        c.create_oval(cx-70, 25, cx+70, 95, fill="#004400", outline=col, width=2)
        c.create_text(cx, 60, text="AB", fill=col, font=(FONT_FAMILY, 15, "bold"))
        c.create_text(cx+90, 60, text="→", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 18, "bold"))
        c.create_oval(cx+110, 30, cx+170, 90, fill="#440000", outline=ACCENT_RED, width=2)
        c.create_text(cx+140, 60, text="A", fill=ACCENT_RED, font=(FONT_FAMILY, 15, "bold"))
        c.create_text(cx+180, 60, text="+", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 15))
        c.create_oval(cx+190, 30, cx+250, 90, fill="#000044", outline=ACCENT_GREEN, width=2)
        c.create_text(cx+220, 60, text="B", fill=ACCENT_GREEN, font=(FONT_FAMILY, 15, "bold"))

    def _draw_displacement(self, c, W, col):
        cx = W // 2
        c.create_text(cx-160, 60, text="A + BC", fill=col, font=(FONT_FAMILY, 14, "bold"))
        c.create_text(cx-50, 60, text="→", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 18, "bold"))
        c.create_text(cx+60, 60, text="AC + B", fill=ACCENT_GREEN, font=(FONT_FAMILY, 14, "bold"))
        c.create_text(cx, 100, text="(A is more reactive than B)",
                      fill=TEXT_SECONDARY, font=(FONT_FAMILY, 9))

    def _draw_neutralisation(self, c, W, col):
        cx = W // 2
        c.create_text(cx-130, 50, text="H⁺", fill=ACCENT_RED, font=(FONT_FAMILY, 20, "bold"))
        c.create_text(cx-80, 50, text="+", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 16))
        c.create_text(cx-30, 50, text="OH⁻", fill="#4488FF", font=(FONT_FAMILY, 20, "bold"))
        c.create_text(cx+20, 50, text="→", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 18))
        c.create_text(cx+80, 50, text="H₂O", fill=ACCENT_GREEN, font=(FONT_FAMILY, 20, "bold"))
        c.create_text(cx, 90, text="Net ionic equation (acid + base → salt + water)",
                      fill=TEXT_SECONDARY, font=(FONT_FAMILY, 9))

    def _draw_generic(self, c, W, col):
        cx = W // 2
        c.create_text(cx, 60, text="Reactants → Products",
                      fill=col, font=(FONT_FAMILY, 16, "bold"))
