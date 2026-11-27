"""
ChemLab – Virtual Chemistry Laboratory
Chanakya University Theme — same to same as chanakyauniversity.edu.in
WHITE background · NAVY BLUE headings · GOLD accents
"""
import customtkinter as ctk
import tkinter as tk
import sys, os, math

sys.path.insert(0, os.path.dirname(__file__))

from utils.storage import init_database
from utils.theme import *

# ── Logo loader ───────────────────────────────────────────────────────────────
_LOGO_CACHE = {}

def _load_logo(size=56):
    if size in _LOGO_CACHE:
        return _LOGO_CACHE[size]
    try:
        from PIL import Image, ImageTk
        assets = os.path.join(os.path.dirname(__file__), "assets")
        fname  = f"logo_{size}.png" if size != 200 else "logo.png"
        path   = os.path.join(assets, fname)
        if not os.path.exists(path):
            path = os.path.join(assets, "logo.png")
        img    = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
        tk_img = ImageTk.PhotoImage(img)
        _LOGO_CACHE[size] = tk_img
        return tk_img
    except Exception as e:
        print(f"Logo load error: {e}")
        return None


def _import_modules():
    global DashboardPage, VirtualExperimentsPage, TitrationPage, PHSimulatorPage
    global ReactionSimulatorPage, MolarMassPage, EquationBalancerPage
    global GraphGeneratorPage, NotebookPage, QuizPage, ReportsPage, SettingsPage
    from modules.dashboard            import DashboardPage
    from modules.virtual_experiments  import VirtualExperimentsPage
    from modules.titration            import TitrationPage
    from modules.ph_simulator         import PHSimulatorPage
    from modules.reaction_simulator   import ReactionSimulatorPage
    from modules.molar_mass           import MolarMassPage
    from modules.equation_balancer    import EquationBalancerPage
    from modules.graph_generator      import GraphGeneratorPage
    from modules.notebook             import NotebookPage
    from modules.quiz                 import QuizPage
    from modules.reports              import ReportsPage
    from modules.settings             import SettingsPage


NAV_ITEMS = [
    ("Dashboard",                   "🏠", "MAIN"),
    ("Virtual Experiments",         "🔬", "MAIN"),
    ("Acid-Base Titration",         "🧪", "EXPERIMENTS"),
    ("pH Simulator",                "🌡",  "EXPERIMENTS"),
    ("Chemical Reaction Simulator", "⚗",  "EXPERIMENTS"),
    ("Molar Mass Calculator",       "⚖",  "TOOLS"),
    ("Chemical Equation Balancer",  "⚡", "TOOLS"),
    ("Scientific Graphs",           "📈", "TOOLS"),
    ("Laboratory Notebook",         "📓", "DATA"),
    ("Chemistry Quiz",              "❓", "DATA"),
    ("Reports",                     "📄", "DATA"),
    ("Settings",                    "⚙",  "DATA"),
]


# ══════════════════════════════════════════════════════════════════════════════
#  SPLASH SCREEN  — white bg, navy text, gold bar
# ══════════════════════════════════════════════════════════════════════════════
class SplashScreen(tk.Toplevel):
    def __init__(self, parent, on_done):
        super().__init__(parent)
        self._on_done = on_done
        self._t = 0
        self._tw_i = 0
        self._progress = 0.0

        self.overrideredirect(True)
        self.configure(bg=CU_WHITE)
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        W, H = 700, 400
        self.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        self.lift(); self.attributes("-topmost", True)
        self._W = W; self._H = H

        self._bg = tk.Canvas(self, width=W, height=H,
                             bg=CU_WHITE, highlightthickness=0)
        self._bg.place(x=0, y=0, relwidth=1, relheight=1)
        self._logo_img = _load_logo(100)
        self._load_msgs = ["Loading periodic table...",
                           "Calibrating virtual burette...",
                           "Mixing reagents...",
                           "Preparing laboratory...",
                           "Ready!"]
        self.after(40, self._animate)

    def _animate(self):
        try:
            if not self.winfo_exists(): return
        except Exception: return
        self._t += 1
        t = self._t
        c = self._bg; W = self._W; H = self._H
        c.delete("all")

        # White background
        c.create_rectangle(0, 0, W, H, fill=CU_WHITE, outline="")

        # Navy border
        c.create_rectangle(0, 0, W-1, H-1, outline=CU_NAVY, fill="", width=2)

        # Gold top bar
        bar_w = int(W * min(1.0, t / 60))
        c.create_rectangle(0, 0, W, 5, fill=CU_OFF_WHITE, outline="")
        c.create_rectangle(0, 0, bar_w, 5, fill=CU_GOLD, outline="")

        # Left — logo + university name
        lx = 160
        if self._logo_img:
            c.create_image(lx, H//2 - 10, image=self._logo_img, anchor="center")
        else:
            # Fallback circle
            c.create_oval(lx-45, H//2-55, lx+45, H//2+35,
                          fill=CU_GOLD, outline="")
            c.create_text(lx, H//2-10, text="CU",
                          font=("Segoe UI", 22, "bold"), fill=CU_WHITE)

        c.create_text(lx, H//2 + 60,
                      text="Chanakya University",
                      font=("Segoe UI", 11, "bold"),
                      fill=CU_NAVY, anchor="center")
        c.create_text(lx, H//2 + 80,
                      text="Bangalore, India",
                      font=("Segoe UI", 9),
                      fill=CU_GREY, anchor="center")

        # Vertical gold divider
        c.create_line(W//2 - 50, H//2 - 80, W//2 - 50, H//2 + 80,
                      fill=CU_GOLD, width=1)

        # Right — typewriter title
        tw_text = "ChemLab"
        if self._tw_i < len(tw_text) and t % 3 == 0:
            self._tw_i += 1
        cursor = "|" if (t//6) % 2 == 0 else " "
        c.create_text(W//2 + 90, H//2 - 50,
                      text=tw_text[:self._tw_i] + cursor,
                      font=("Segoe UI", 38, "bold"),
                      fill=CU_NAVY, anchor="center")

        if self._tw_i >= len(tw_text):
            sv = min(1.0, (t - self._tw_i*3 - 8) / 22)
            if sv > 0:
                # Gold underline under title
                c.create_line(W//2 + 90 - 80, H//2 - 25,
                              W//2 + 90 + 80, H//2 - 25,
                              fill=CU_GOLD, width=3)
                c.create_text(W//2 + 90, H//2,
                              text="Virtual Chemistry Laboratory",
                              font=("Segoe UI", 13),
                              fill=CU_GREY, anchor="center")
                c.create_text(W//2 + 90, H//2 + 22,
                              text="B.Sc. Chemistry",
                              font=("Segoe UI", 10),
                              fill=CU_GOLD, anchor="center")

        # Progress bar — navy track, gold fill
        self._progress = min(1.0, t / 88)
        bx, by = W//2 - 160, H - 50; bw, bh = 320, 5
        c.create_rectangle(bx, by, bx+bw, by+bh,
                           fill=CU_BORDER, outline="")
        filled = int(bw * self._progress)
        if filled > 0:
            c.create_rectangle(bx, by, bx+filled, by+bh,
                               fill=CU_GOLD, outline="")

        mi = min(int(t/18), len(self._load_msgs)-1)
        c.create_text(W//2, H-28, text=self._load_msgs[mi],
                      font=("Segoe UI", 9), fill=CU_GOLD_DARK, anchor="center")

        if t >= 95:
            self.destroy(); self._on_done(); return
        self.after(40, self._animate)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APP
# ══════════════════════════════════════════════════════════════════════════════
class ChemLabApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ChemLab – Virtual Chemistry Laboratory")
        self.geometry("1300x820")
        self.minsize(1024, 680)
        ctk.set_appearance_mode("light")     # LIGHT mode — white background
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=CU_WHITE)

        init_database()
        _import_modules()

        self._pages  = {}
        self._current = None
        self._sidebar_buttons  = {}
        self._nav_indicators   = {}
        self._sidebar_logo_img = None

        self.withdraw()
        SplashScreen(self, self._after_splash)

    def _after_splash(self):
        self._build_layout()
        self._navigate("Dashboard")
        self.deiconify()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar — deep navy
        self._sidebar = tk.Frame(self, bg=CU_NAVY, width=SIDEBAR_W)
        self._sidebar.grid(row=0, column=0, sticky="nsew")
        self._sidebar.grid_propagate(False)
        self._build_sidebar()

        # Content — white
        self._content_area = ctk.CTkFrame(self, fg_color=CU_WHITE, corner_radius=0)
        self._content_area.grid(row=0, column=1, sticky="nsew")
        self._content_area.grid_rowconfigure(0, weight=1)
        self._content_area.grid_columnconfigure(0, weight=1)

    def _build_sidebar(self):
        # ── Logo header ───────────────────────────────────────────────────
        logo_f = tk.Frame(self._sidebar, bg=CU_NAVY, height=HEADER_H + 10)
        logo_f.pack(fill="x")
        logo_f.pack_propagate(False)

        # Logo image
        self._sidebar_logo_img = _load_logo(56)
        if self._sidebar_logo_img:
            tk.Label(logo_f, image=self._sidebar_logo_img,
                     bg=CU_NAVY, bd=0).pack(side="left", padx=(10, 6), pady=8)
        else:
            # Fallback text circle
            tk.Label(logo_f, text="CU",
                     font=("Segoe UI", 16, "bold"),
                     fg=CU_GOLD, bg=CU_NAVY).pack(side="left", padx=10)

        # Text beside logo
        txt_f = tk.Frame(logo_f, bg=CU_NAVY)
        txt_f.pack(side="left", fill="y", pady=8)
        tk.Label(txt_f, text="ChemLab",
                 font=("Segoe UI", 15, "bold"),
                 fg=CU_GOLD, bg=CU_NAVY,
                 anchor="w").pack(anchor="w")
        tk.Label(txt_f, text="Chanakya University",
                 font=("Segoe UI", 8),
                 fg=CU_GOLD_LIGHT, bg=CU_NAVY,
                 anchor="w").pack(anchor="w")
        tk.Label(txt_f, text="Virtual Laboratory",
                 font=("Segoe UI", 7),
                 fg=CU_LIGHT_GREY, bg=CU_NAVY,
                 anchor="w").pack(anchor="w")

        # Gold bottom border on header
        tk.Frame(self._sidebar, bg=CU_GOLD, height=2).pack(fill="x")

        # ── Nav scroll ────────────────────────────────────────────────────
        nav_outer = tk.Frame(self._sidebar, bg=CU_NAVY)
        nav_outer.pack(fill="both", expand=True)

        # Scrollable nav using a canvas + inner frame
        nav_canvas = tk.Canvas(nav_outer, bg=CU_NAVY,
                               highlightthickness=0, bd=0)
        scrollbar  = tk.Scrollbar(nav_outer, orient="vertical",
                                   command=nav_canvas.yview)
        nav_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        nav_canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(nav_canvas, bg=CU_NAVY)
        nav_canvas.create_window((0, 0), window=inner, anchor="nw",
                                  width=SIDEBAR_W - 16)
        inner.bind("<Configure>",
                   lambda e: nav_canvas.configure(
                       scrollregion=nav_canvas.bbox("all")))

        # Section groups
        last_section = None
        section_labels = {
            "MAIN":        "MAIN",
            "EXPERIMENTS": "EXPERIMENTS",
            "TOOLS":       "TOOLS",
            "DATA":        "DATA & REPORTS",
        }
        for name, icon, section in NAV_ITEMS:
            if section != last_section:
                last_section = section
                # Section label
                tk.Frame(inner, bg=CU_GOLD_LIGHT, height=1).pack(
                    fill="x", padx=12, pady=(10, 2))
                tk.Label(inner,
                         text=section_labels.get(section, section),
                         font=("Segoe UI", 7, "bold"),
                         fg=CU_GOLD_PALE, bg=CU_NAVY,
                         anchor="w").pack(fill="x", padx=14, pady=(0, 2))

            # Button row
            btn_row = tk.Frame(inner, bg=CU_NAVY)
            btn_row.pack(fill="x", padx=6, pady=1)

            # Active indicator bar
            indicator = tk.Frame(btn_row, width=3, bg=CU_NAVY)
            indicator.pack(side="left", fill="y")
            self._nav_indicators[name] = indicator

            btn = tk.Button(
                btn_row,
                text=f"  {icon}  {name}",
                font=("Segoe UI", 10),
                anchor="w",
                fg=CU_LIGHT_GREY,
                bg=CU_NAVY,
                activebackground=CU_NAVY_MID,
                activeforeground=CU_GOLD,
                relief="flat", bd=0,
                height=1, padx=4, pady=5,
                cursor="hand2",
                command=lambda n=name: self._navigate(n),
            )
            btn.pack(side="left", fill="x", expand=True)
            self._sidebar_buttons[name] = btn

        # ── Bottom status ─────────────────────────────────────────────────
        tk.Frame(self._sidebar, bg=CU_GOLD, height=1).pack(fill="x")
        bot_f = tk.Frame(self._sidebar, bg=CU_NAVY, height=32)
        bot_f.pack(fill="x")
        bot_f.pack_propagate(False)
        tk.Label(bot_f,
                 text="● v1.0  ·  Academic Edition",
                 font=("Segoe UI", 8),
                 fg=CU_GOLD_LIGHT, bg=CU_NAVY).pack(side="left", padx=12, pady=8)

    # ── Navigation with slide transition ──────────────────────────────────────
    def _navigate(self, name: str):
        # Deactivate previous
        if self._current and self._current in self._sidebar_buttons:
            self._sidebar_buttons[self._current].configure(
                fg=CU_LIGHT_GREY, bg=CU_NAVY)
            if self._current in self._nav_indicators:
                self._nav_indicators[self._current].configure(bg=CU_NAVY)

        # Activate new
        if name in self._sidebar_buttons:
            self._sidebar_buttons[name].configure(
                fg=CU_GOLD, bg=CU_NAVY_MID,
                font=("Segoe UI", 10, "bold"))
        if name in self._nav_indicators:
            self._nav_indicators[name].configure(bg=CU_GOLD)

        old_name  = self._current
        self._current = name

        if name not in self._pages:
            page = self._create_page(name)
            if page is None: return
            page.grid(row=0, column=0, sticky="nsew", in_=self._content_area)
            self._pages[name] = page
        else:
            if name == "Dashboard" and hasattr(self._pages[name], "refresh"):
                self._pages[name].refresh()

        self._slide_transition(old_name, name)

    def _slide_transition(self, old_name, new_name):
        new_page = self._pages.get(new_name)
        old_page = self._pages.get(old_name)
        if not new_page: return
        W = self._content_area.winfo_width() or 900
        for p in self._pages.values(): p.grid_remove()
        new_page.place(in_=self._content_area, x=W, y=0, relwidth=1, relheight=1)
        if old_page:
            old_page.place(in_=self._content_area, x=0, y=0, relwidth=1, relheight=1)

        def step(i):
            try:
                if not self.winfo_exists(): return
            except Exception: return
            ease = 1 - (1 - i/8) ** 3
            nx = int(W*(1-ease)); ox = int(-W*ease)
            try:
                new_page.place_configure(x=nx)
                if old_page: old_page.place_configure(x=ox)
            except Exception: pass
            if i < 8:
                self.after(18, lambda: step(i+1))
            else:
                if old_page: old_page.place_forget()
                new_page.place_forget()
                new_page.grid(row=0, column=0, sticky="nsew",
                              in_=self._content_area)
        step(0)

    def _create_page(self, name: str):
        nav = self._navigate
        mapping = {
            "Dashboard":                   lambda: DashboardPage(self._content_area, nav),
            "Virtual Experiments":         lambda: VirtualExperimentsPage(self._content_area, nav),
            "Acid-Base Titration":         lambda: TitrationPage(self._content_area, nav),
            "pH Simulator":                lambda: PHSimulatorPage(self._content_area, nav),
            "Chemical Reaction Simulator": lambda: ReactionSimulatorPage(self._content_area, nav),
            "Molar Mass Calculator":       lambda: MolarMassPage(self._content_area, nav),
            "Chemical Equation Balancer":  lambda: EquationBalancerPage(self._content_area, nav),
            "Scientific Graphs":           lambda: GraphGeneratorPage(self._content_area, nav),
            "Laboratory Notebook":         lambda: NotebookPage(self._content_area, nav),
            "Chemistry Quiz":              lambda: QuizPage(self._content_area, nav),
            "Reports":                     lambda: ReportsPage(self._content_area, nav),
            "Settings":                    lambda: SettingsPage(self._content_area, nav),
        }
        factory = mapping.get(name)
        return factory() if factory else None


if __name__ == "__main__":
    app = ChemLabApp()
    app.mainloop()
