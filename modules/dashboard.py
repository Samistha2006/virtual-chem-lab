"""
ChemLab Dashboard — Exact Chanakya University Style
WHITE background + NAVY BLUE tiles + WHITE text + GOLD accents
"""
import customtkinter as ctk
import tkinter as tk
import datetime

from utils.theme import *
from utils.storage import get_experiment_count, get_experiment_history


class DashboardPage(ctk.CTkFrame):

    def __init__(self, parent, navigate_callback):
        super().__init__(parent, fg_color=CU_WHITE)
        self.navigate   = navigate_callback
        self._t         = 0
        self._running   = True
        self._exp_count = get_experiment_count()
        self._history   = get_experiment_history(limit=5)
        self._tw_text   = "Welcome to ChemLab"
        self._tw_i      = 0
        self._build()
        self._tick()

    def _build(self):
        # Top header — white bg, navy text
        hdr = tk.Frame(self, bg=CU_WHITE, height=56)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="ChemLab  —  Virtual Chemistry Laboratory",
                 font=("Segoe UI", 16, "bold"),
                 fg=CU_NAVY, bg=CU_WHITE).pack(side="left", padx=20, pady=12)
        now = datetime.datetime.now().strftime("%d %B %Y")
        tk.Label(hdr, text=now,
                 font=("Segoe UI", 10),
                 fg=CU_GREY, bg=CU_WHITE).pack(side="right", padx=20)
        tk.Frame(self, bg=CU_GOLD, height=3).pack(fill="x")

        # Scroll content — white bg
        scroll = ctk.CTkScrollableFrame(self, fg_color=CU_WHITE,
                                        scrollbar_button_color=CU_BORDER)
        scroll.pack(fill="both", expand=True)

        self._build_hero(scroll)
        self._build_stats(scroll)
        self._build_cards(scroll)
        self._build_history(scroll)
        self._build_safety(scroll)

    # ══════════════════════════════════════════════════════════════════════════
    # HERO — Navy blue section, white text
    # ══════════════════════════════════════════════════════════════════════════
    def _build_hero(self, parent):
        hero = tk.Frame(parent, bg=CU_NAVY)
        hero.pack(fill="x")
        tk.Frame(hero, bg=CU_GOLD, height=4).pack(fill="x")

        inner = tk.Frame(hero, bg=CU_NAVY)
        inner.pack(fill="x", padx=28, pady=22)
        inner.columnconfigure(0, weight=1)
        inner.columnconfigure(1, weight=0)

        # Left — white text on navy
        left = tk.Frame(inner, bg=CU_NAVY)
        left.grid(row=0, column=0, sticky="w")

        self._hero_lbl = tk.Label(left, text="",
                                  font=("Segoe UI", 28, "bold"),
                                  fg=CU_WHITE, bg=CU_NAVY, anchor="w")
        self._hero_lbl.pack(anchor="w")

        tk.Label(left,
                 text="Your Interactive Virtual Chemistry Laboratory",
                 font=("Segoe UI", 13),
                 fg=CU_LIGHT_GREY, bg=CU_NAVY).pack(anchor="w", pady=(4, 0))
        tk.Label(left,
                 text="Chanakya University  ·  B.Sc. Chemistry ·  Virtual Lab",
                 font=("Segoe UI", 10),
                 fg=CU_GOLD, bg=CU_NAVY).pack(anchor="w", pady=(2, 12))

        # CTA buttons
        btn_row = tk.Frame(left, bg=CU_NAVY)
        btn_row.pack(anchor="w")
        ctk.CTkButton(btn_row, text="▶   Open Experiments",
                      command=lambda: self.navigate("Virtual Experiments"),
                      fg_color=CU_GOLD, hover_color=CU_GOLD_LIGHT,
                      text_color=CU_NAVY,
                      font=("Segoe UI", 12, "bold"),
                      corner_radius=6, height=40, width=210).pack(side="left")
        ctk.CTkButton(btn_row, text="  View Modules",
                      command=lambda: self.navigate("Virtual Experiments"),
                      fg_color=CU_NAVY_MID, hover_color=CU_NAVY_LIGHT,
                      text_color=CU_WHITE,
                      font=("Segoe UI", 11),
                      corner_radius=6, height=40, width=155,
                      border_color=CU_GOLD, border_width=1).pack(side="left", padx=(10, 0))

        # Right — badges (navy bg, white text)
        right = tk.Frame(inner, bg=CU_NAVY)
        right.grid(row=0, column=1, sticky="e", padx=(30, 0))
        for val, label in [(str(self._exp_count), "Experiments"),
                           ("9", "Modules"), ("35", "Questions")]:
            bf = tk.Frame(right, bg=CU_NAVY_MID,
                          highlightbackground=CU_GOLD, highlightthickness=1)
            bf.pack(anchor="e", pady=4, ipadx=16, ipady=6)
            tk.Label(bf, text=val,
                     font=("Segoe UI", 22, "bold"),
                     fg=CU_WHITE, bg=CU_NAVY_MID).pack()
            tk.Label(bf, text=label,
                     font=("Segoe UI", 9),
                     fg=CU_GOLD, bg=CU_NAVY_MID).pack()

        tk.Frame(hero, bg=CU_GOLD, height=2).pack(fill="x")

    # ══════════════════════════════════════════════════════════════════════════
    # STATS — Navy blue tiles, white text
    # ══════════════════════════════════════════════════════════════════════════
    def _build_stats(self, parent):
        sec = tk.Frame(parent, bg=CU_WHITE)
        sec.pack(fill="x", padx=20, pady=(22, 6))
        tk.Label(sec, text="Laboratory Overview",
                 font=("Segoe UI", 15, "bold"),
                 fg=CU_NAVY, bg=CU_WHITE).pack(side="left")
        tk.Frame(sec, bg=CU_GOLD, height=2, width=50).pack(
            side="left", padx=(10, 0), pady=8)

        row = tk.Frame(parent, bg=CU_WHITE)
        row.pack(fill="x", padx=20, pady=(0, 20))
        for ci in range(4):
            row.columnconfigure(ci, weight=1, uniform="stat")

        stats = [
            (str(self._exp_count), "Experiments Completed", "🧫"),
            ("9",                  "Available Modules",      "🔬"),
            ("35",                 "Quiz Questions",          "📊"),
            ("PDF",                "Report Generator",        "📄"),
        ]
        self._stat_canvases = []
        for ci, (val, lbl, icon) in enumerate(stats):
            c = tk.Canvas(row, bg=CU_NAVY, highlightthickness=0, height=100)
            c.grid(row=0, column=ci, padx=6, sticky="nsew")
            c._val = val; c._lbl = lbl; c._icon = icon
            c._num = 0; c._t = 0
            try:    c._target = int(val)
            except: c._target = None
            self._stat_canvases.append(c)
            self._draw_stat(c)

    def _draw_stat(self, c):
        c.update_idletasks()
        CW = c.winfo_width() or 220; CH = 100
        c.delete("all")
        c.create_rectangle(0, 0, CW, CH, fill=CU_NAVY, outline="")
        c.create_rectangle(0, 0, 4, CH, fill=CU_GOLD, outline="")
        c.create_text(28, CH//2 - 8, text=c._icon,
                      font=("Segoe UI", 20), fill=CU_WHITE)
        display = str(c._num) if c._target is not None else c._val
        c.create_text(CW - 12, CH//2 - 12, text=display,
                      font=("Segoe UI", 20, "bold"),
                      fill=CU_WHITE, anchor="e")
        c.create_text(CW - 12, CH//2 + 10, text=c._lbl,
                      font=("Segoe UI", 8),
                      fill=CU_LIGHT_GREY, anchor="e")
        c.create_rectangle(0, CH-3, CW, CH, fill=CU_GOLD, outline="")

    # ══════════════════════════════════════════════════════════════════════════
    # CARDS — Navy blue tiles, white text
    # ══════════════════════════════════════════════════════════════════════════
    MODULES = [
        ("🧪", "Acid-Base Titration",   "Acid-Base Titration",
         "Interactive burette · M₁V₁=M₂V₂\nlive titration curve"),
        ("🌡", "pH Simulator",          "pH Simulator",
         "pH scale · indicator colours\nH⁺ concentration display"),
        ("⚗",  "Reaction Simulator",    "Chemical Reaction Simulator",
         "10 verified reactions\nwith real observations"),
        ("⚖",  "Molar Mass",            "Molar Mass Calculator",
         "Formula parser · nested brackets\nIUPAC atomic masses"),
        ("⚡",  "Equation Balancer",     "Chemical Equation Balancer",
         "SVD linear algebra\nauto-balancing algorithm"),
        ("📈",  "Scientific Graphs",     "Scientific Graphs",
         "Plot line · scatter · bar\nexport as PNG"),
        ("📓",  "Lab Notebook",          "Laboratory Notebook",
         "SQLite persistent storage\nexperiment records"),
        ("❓",  "Chemistry Quiz",        "Chemistry Quiz",
         "35 questions · instant feedback\nscore history"),
        ("📄",  "Reports",              "Reports",
         "Professional A4 PDF\nacademic lab reports"),
    ]

    def _build_cards(self, parent):
        sec = tk.Frame(parent, bg=CU_WHITE)
        sec.pack(fill="x", padx=20, pady=(4, 8))
        tk.Label(sec, text="Quick Access",
                 font=("Segoe UI", 15, "bold"),
                 fg=CU_NAVY, bg=CU_WHITE).pack(side="left")
        tk.Frame(sec, bg=CU_GOLD, height=2, width=50).pack(
            side="left", padx=(10, 0), pady=8)

        grid = tk.Frame(parent, bg=CU_WHITE)
        grid.pack(fill="x", padx=20, pady=(0, 20))
        for ci in range(3):
            grid.columnconfigure(ci, weight=1, uniform="card")

        self._card_canvases = []
        for idx, (icon, title, nav_key, desc) in enumerate(self.MODULES):
            ri, ci = divmod(idx, 3)
            self._make_card(grid, ri, ci, icon, title, nav_key, desc, idx)

    def _make_card(self, parent, row, col, icon, title, nav_key, desc, idx):
        c = tk.Canvas(parent, bg=CU_NAVY,
                      highlightthickness=1,
                      highlightbackground=CU_GOLD_LIGHT,
                      height=130, cursor="hand2")
        c.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        c._hover = False; c._hover_t = 0.0; c._nav = nav_key
        c._drawn = False
        self._card_canvases.append(c)

        def draw_card():
            try:
                if not c.winfo_exists(): return
            except Exception: return
            c.delete("all")
            c.update_idletasks()
            CW = c.winfo_width() or 300; CH = 130
            ht = c._hover_t

            # Background — navy, slightly lighter on hover
            bg = CU_NAVY_MID if ht > 0.4 else CU_NAVY
            c.create_rectangle(0, 0, CW, CH, fill=bg, outline="")

            # Gold left bar thickens on hover
            bar_w = int(3 + ht * 3)
            c.create_rectangle(0, 0, bar_w, CH, fill=CU_GOLD, outline="")

            # Top strip — navy
            c.create_rectangle(0, 0, CW, 44, fill=CU_NAVY, outline="")
            c.create_line(0, 44, CW, 44, fill=CU_GOLD, width=1)

            # Icon white
            c.create_text(CW // 2, 22, text=icon,
                          font=("Segoe UI", 20), fill=CU_WHITE)

            # Title — WHITE
            c.create_text(bar_w + 8, 56, text=title,
                          font=("Segoe UI", 10, "bold"),
                          fill=CU_WHITE, anchor="w")

            # Description — light grey
            for li, line in enumerate(desc.split("\n")):
                c.create_text(bar_w + 8, 72 + li * 13, text=line,
                              font=("Segoe UI", 8),
                              fill=CU_LIGHT_GREY, anchor="w")

            # "Open →" gold on hover
            if ht > 0.3:
                alpha = min(1.0, ht * 2)
                r, g, b = int(CU_GOLD[1:3], 16), int(CU_GOLD[3:5], 16), int(CU_GOLD[5:7], 16)
                col = f"#{int(r*alpha):02x}{int(g*alpha):02x}{int(b*alpha):02x}"
                c.create_text(CW - 10, 118, text="Open →",
                              font=("Segoe UI", 9, "bold"),
                              fill=col, anchor="e")

            # Bottom gold
            c.create_rectangle(0, CH - 3, CW, CH, fill=CU_GOLD, outline="")
            c._drawn = True

        c._draw_fn = draw_card
        self.after(idx * 50 + 100, draw_card)

        def on_enter(e): c._hover = True
        def on_leave(e): c._hover = False
        def on_click(e): self.navigate(nav_key)
        c.bind("<Enter>", on_enter)
        c.bind("<Leave>", on_leave)
        c.bind("<Button-1>", on_click)

    # ══════════════════════════════════════════════════════════════════════════
    # HISTORY — white bg, navy text
    # ══════════════════════════════════════════════════════════════════════════
    def _build_history(self, parent):
        sec = tk.Frame(parent, bg=CU_WHITE)
        sec.pack(fill="x", padx=20, pady=(4, 8))
        tk.Label(sec, text="Recent Experiment History",
                 font=("Segoe UI", 15, "bold"),
                 fg=CU_NAVY, bg=CU_WHITE).pack(side="left")
        tk.Frame(sec, bg=CU_GOLD, height=2, width=50).pack(
            side="left", padx=(10, 0), pady=8)

        frame = tk.Frame(parent, bg=CU_WHITE,
                         highlightbackground=CU_BORDER, highlightthickness=1)
        frame.pack(fill="x", padx=20, pady=(0, 20))
        tk.Frame(frame, bg=CU_GOLD, height=3).pack(fill="x")

        if not self._history:
            tk.Label(frame,
                     text="No experiments yet. Open a module to begin!",
                     font=("Segoe UI", 10), fg=CU_GREY,
                     bg=CU_WHITE).pack(pady=18)
            return

        for i, entry in enumerate(self._history):
            row_f = tk.Frame(frame, bg=CU_WHITE)
            row_f.pack(fill="x", padx=16, pady=0)
            dot = tk.Canvas(row_f, width=10, height=10,
                            bg=CU_WHITE, highlightthickness=0)
            dot.pack(side="left", padx=(0, 8), pady=10)
            dot.create_oval(1, 1, 9, 9, fill=CU_GOLD, outline="")
            tk.Label(row_f,
                     text=f"{entry.get('module_name','')}  —  "
                          f"{entry.get('experiment_name','')}",
                     font=("Segoe UI", 10), fg=CU_NAVY,
                     bg=CU_WHITE).pack(side="left")
            ts = entry.get("performed_at", "")[:16]
            tk.Label(row_f, text=ts,
                     font=("Consolas", 8), fg=CU_GREY,
                     bg=CU_WHITE).pack(side="right")
            if i < len(self._history) - 1:
                tk.Frame(frame, bg=CU_BORDER, height=1).pack(fill="x", padx=16)

    # ══════════════════════════════════════════════════════════════════════════
    # SAFETY
    # ══════════════════════════════════════════════════════════════════════════
    def _build_safety(self, parent):
        note = tk.Frame(parent, bg=CU_OFF_WHITE,
                        highlightbackground=CU_GOLD, highlightthickness=1)
        note.pack(fill="x", padx=20, pady=(4, 24))
        inner = tk.Frame(note, bg=CU_OFF_WHITE)
        inner.pack(fill="x", padx=14, pady=10)
        tk.Label(inner, text="⚠",
                 font=("Segoe UI", 14),
                 fg=CU_GOLD, bg=CU_OFF_WHITE).pack(side="left", padx=(0, 8))
        tk.Label(inner,
                 text="Safety Notice:  ChemLab is a simulation tool for educational "
                      "purposes only.  All values are illustrative models.  "
                      "Never perform real experiments without proper supervision.",
                 font=("Segoe UI", 9), fg=CU_GREY, bg=CU_OFF_WHITE,
                 wraplength=850, justify="left").pack(side="left")

    # ══════════════════════════════════════════════════════════════════════════
    # TICK
    # ══════════════════════════════════════════════════════════════════════════
    def _tick(self):
        try:
            if not self.winfo_exists() or not self._running: return
        except Exception: return
        self._t += 1
        t = self._t

        # Typewriter hero title
        if self._tw_i < len(self._tw_text) and t % 2 == 0:
            self._tw_i += 1
            try:
                self._hero_lbl.configure(text=self._tw_text[:self._tw_i])
            except Exception: pass

        # Animate stat counters
        for c in self._stat_canvases:
            try:
                if not c.winfo_exists(): continue
            except Exception: continue
            c._t += 1
            if c._target is not None and c._num < c._target:
                c._num = min(c._num + max(1, c._target // 18), c._target)
                self._draw_stat(c)
            elif c._t == 1:
                self._draw_stat(c)

        # Card hover
        for c in self._card_canvases:
            try:
                if not c.winfo_exists(): continue
            except Exception: continue
            if not c._drawn:
                if hasattr(c, "_draw_fn"):
                    c._draw_fn()
                continue
            target = 1.0 if c._hover else 0.0
            prev = c._hover_t
            c._hover_t += (target - c._hover_t) * 0.16
            if abs(c._hover_t - prev) > 0.01 and hasattr(c, "_draw_fn"):
                c._draw_fn()

        self.after(60, self._tick)

    def refresh(self):
        self._running = False
        for w in self.winfo_children(): w.destroy()
        self._t = 0; self._running = True; self._tw_i = 0
        self._exp_count = get_experiment_count()
        self._history   = get_experiment_history(limit=5)
        self._build()
        self._tick()
