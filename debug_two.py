"""Debug molar mass and equation balancer live."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ["PYTHONIOENCODING"] = "utf-8"

import customtkinter as ctk
ctk.set_appearance_mode("dark")

root = ctk.CTk()
root.geometry("1280x800")
root.title("Debug - Molar Mass & Equation Balancer")

from utils.theme import BG_DARK
from utils.storage import init_database
init_database()

navigate = lambda n: print(f"navigate -> {n}")

# ── Tab bar ───────────────────────────────────────────────────────────────────
tab = ctk.CTkTabview(root, fg_color=BG_DARK)
tab.pack(fill="both", expand=True)
tab.add("Molar Mass")
tab.add("Equation Balancer")

try:
    from modules.molar_mass import MolarMassPage
    mm = MolarMassPage(tab.tab("Molar Mass"), navigate)
    mm.pack(fill="both", expand=True)
    print("MolarMassPage: OK")
except Exception as e:
    import traceback; traceback.print_exc()
    ctk.CTkLabel(tab.tab("Molar Mass"),
                 text=f"ERROR:\n{e}", text_color="red").pack(expand=True)

try:
    from modules.equation_balancer import EquationBalancerPage
    eb = EquationBalancerPage(tab.tab("Equation Balancer"), navigate)
    eb.pack(fill="both", expand=True)
    print("EquationBalancerPage: OK")
except Exception as e:
    import traceback; traceback.print_exc()
    ctk.CTkLabel(tab.tab("Equation Balancer"),
                 text=f"ERROR:\n{e}", text_color="red").pack(expand=True)

root.mainloop()
