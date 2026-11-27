"""
Headless test: instantiates every page class to catch any import-time
or __init__ errors that only appear when CTk widgets are actually built.
Runs with a real (withdrawn) Tk root so widgets can be created.
"""
import sys, os, traceback
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
sys.path.insert(0, os.path.dirname(__file__))

import customtkinter as ctk
ctk.set_appearance_mode("dark")

root = ctk.CTk()
root.geometry("1280x800")
root.withdraw()   # don't show the window

results = {}

pages = {
    "dashboard":           ("modules.dashboard",           "DashboardPage"),
    "virtual_experiments": ("modules.virtual_experiments", "VirtualExperimentsPage"),
    "titration":           ("modules.titration",           "TitrationPage"),
    "ph_simulator":        ("modules.ph_simulator",        "PHSimulatorPage"),
    "reaction_simulator":  ("modules.reaction_simulator",  "ReactionSimulatorPage"),
    "molar_mass":          ("modules.molar_mass",          "MolarMassPage"),
    "equation_balancer":   ("modules.equation_balancer",   "EquationBalancerPage"),
    "graph_generator":     ("modules.graph_generator",     "GraphGeneratorPage"),
    "notebook":            ("modules.notebook",            "NotebookPage"),
    "quiz":                ("modules.quiz",                "QuizPage"),
    "reports":             ("modules.reports",             "ReportsPage"),
    "settings":            ("modules.settings",            "SettingsPage"),
}

dummy_navigate = lambda name: None

for key, (module_path, class_name) in pages.items():
    try:
        mod = __import__(module_path, fromlist=[class_name])
        cls = getattr(mod, class_name)
        # Create a plain CTkFrame as dummy parent
        parent = ctk.CTkFrame(root, fg_color="#0D1B2A")
        parent.pack(fill="both", expand=True)
        page = cls(parent, dummy_navigate)
        # Force widget creation by updating idletasks
        root.update_idletasks()
        parent.destroy()
        results[key] = "PASS"
    except Exception as e:
        results[key] = f"FAIL: {e}"
        traceback.print_exc()

root.destroy()

print("\n" + "="*60)
print("ChemLab Module Instantiation Tests")
print("="*60)
passed = 0
for k, v in results.items():
    icon = "✓" if v == "PASS" else "✗"
    print(f"  {icon} {k:<25} {v}")
    if v == "PASS": passed += 1
print("="*60)
print(f"Results: {passed}/{len(results)} passed")
if passed == len(results):
    print("ALL MODULES OK — ready to run")

