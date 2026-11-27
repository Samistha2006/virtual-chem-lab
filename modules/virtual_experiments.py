"""
ChemLab – Virtual Experiments Landing Page
"""
import customtkinter as ctk
from utils.theme import *

EXPERIMENTS = [
    {
        "icon": "🧪",
        "title": "Acid-Base Titration",
        "description": "Perform a virtual titration with a burette and conical flask. "
                       "Watch indicator colour changes and plot the titration curve in real time.",
        "highlights": ["Interactive burette", "Live titration curve", "M₁V₁ = M₂V₂ calculation",
                       "4 acids & 4 bases", "5 indicators"],
        "nav": "Acid-Base Titration",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Intermediate",
    },
    {
        "icon": "🌡️",
        "title": "pH Simulator",
        "description": "Visualise the pH scale interactively. Enter any pH value and see the "
                       "indicator colour, hydrogen ion concentration, and classification.",
        "highlights": ["Colourful pH scale", "12 preset solutions", "H⁺ concentration display",
                       "pH history chart", "Logarithmic scale explanation"],
        "nav": "pH Simulator",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Beginner",
    },
    {
        "icon": "⚗️",
        "title": "Chemical Reaction Simulator",
        "description": "Explore 10 verified educational chemical reactions. View balanced equations, "
                       "observations, and explanations in beginner-friendly language.",
        "highlights": ["10 verified reactions", "5 reaction types", "Colour change animations",
                       "Safety notes included", "Schematic diagrams"],
        "nav": "Chemical Reaction Simulator",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Beginner",
    },
    {
        "icon": "⚖️",
        "title": "Molar Mass Calculator",
        "description": "Enter any chemical formula and get the exact molar mass with a full "
                       "element-by-element breakdown and step-by-step calculation.",
        "highlights": ["Supports Ca(OH)₂, C₆H₁₂O₆ etc.", "Nested parentheses", "IUPAC atomic masses",
                       "Step-by-step breakdown", "92 elements included"],
        "nav": "Molar Mass Calculator",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Beginner",
    },
    {
        "icon": "⚡",
        "title": "Chemical Equation Balancer",
        "description": "Enter any unbalanced chemical equation and balance it automatically using "
                       "linear algebra. Verifies atom counts on both sides.",
        "highlights": ["SVD null-space algorithm", "No hardcoded answers", "Atom count verification",
                       "Conservation of mass display", "10 example equations"],
        "nav": "Chemical Equation Balancer",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Intermediate",
    },
    {
        "icon": "📈",
        "title": "Scientific Graph Generator",
        "description": "Plot your own experimental data as line graphs, scatter plots, bar charts "
                       "or area charts. Export graphs as PNG files.",
        "highlights": ["4 chart types", "5 sample datasets", "Custom axis labels",
                       "Export as PNG", "Grid and data point options"],
        "nav": "Scientific Graphs",
        "color": CU_GOLD_LIGHT,
        "difficulty": "Beginner",
    },
]

DIFF_COLORS = {
    "Beginner":     ACCENT_GREEN,
    "Intermediate": ACCENT_YELLOW,
    "Advanced":     ACCENT_RED,
}


class VirtualExperimentsPage(ctk.CTkFrame):
    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.navigate = navigate_callback
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CU_NAVY, corner_radius=0, height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🔬  Virtual Experiments",
                     font=FONT_H2, text_color=CU_GOLD_LIGHT).pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(hdr, text="Choose an experiment to begin",
                     font=FONT_SMALL, text_color=CU_WHITE).pack(side="right", padx=20)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=12, pady=10)

        ctk.CTkLabel(scroll, text="Available Experiments",
                     font=FONT_H2, text_color=CU_NAVY).pack(anchor="w", padx=4, pady=(4, 10))

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x")
        grid.columnconfigure((0, 1), weight=1, uniform="exp")

        for idx, exp in enumerate(EXPERIMENTS):
            row, col = divmod(idx, 2)
            card = ctk.CTkFrame(grid, fg_color=CU_NAVY, corner_radius=CORNER,
                                border_color=CU_GOLD_LIGHT, border_width=1)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=16, pady=14, fill="both", expand=True)

            # Header row
            head = ctk.CTkFrame(inner, fg_color="transparent")
            head.pack(fill="x")
            ctk.CTkLabel(head, text=exp["icon"], font=(FONT_FAMILY, 30)).pack(side="left")
            head_text = ctk.CTkFrame(head, fg_color="transparent")
            head_text.pack(side="left", padx=10, fill="x", expand=True)
            ctk.CTkLabel(head_text, text=exp["title"], font=(FONT_FAMILY, 15, "bold"),
                         text_color=CU_WHITE).pack(anchor="w")
            diff_col = DIFF_COLORS.get(exp["difficulty"], ACCENT)
            ctk.CTkLabel(head_text, text=f"  {exp['difficulty']}  ",
                         font=(FONT_FAMILY, 9, "bold"), text_color=BG_DARK,
                         fg_color=diff_col, corner_radius=4).pack(anchor="w")

            # Description
            ctk.CTkLabel(inner, text=exp["description"], font=FONT_BODY,
                         text_color=CU_OFF_WHITE, wraplength=420,
                         justify="left").pack(anchor="w", pady=(8, 6))

            # Highlights
            hl_frame = ctk.CTkFrame(inner, fg_color="transparent")
            hl_frame.pack(anchor="w", pady=(0, 10))
            for i, hl in enumerate(exp["highlights"]):
                ctk.CTkLabel(hl_frame, text=f"✓ {hl}", font=FONT_SMALL,
                             text_color=CU_WHITE).grid(row=i//2, column=i%2,
                                                           sticky="w", padx=(0, 20), pady=1)

            # Open button
            ctk.CTkButton(inner, text=f"Open {exp['title']}  →",
                          command=lambda n=exp["nav"]: self.navigate(n),
                          fg_color=CU_NAVY_MID, hover_color=CU_NAVY_LIGHT,
                          text_color=CU_WHITE, font=(FONT_FAMILY, 11, "bold"),
                          corner_radius=8, height=36).pack(fill="x")
