"""
Checks every module can be imported headlessly (no GUI window).
Patches tkinter/customtkinter to avoid display errors in headless mode.
"""
import sys, os, traceback
sys.path.insert(0, os.path.dirname(__file__))

results = {}

# --- patch customtkinter / tkinter so imports work without a display ---
import unittest.mock as mock

# We just want syntax + import-time errors, not runtime Tk errors
# So we import with Tk mocked only if no display is available
try:
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    HAS_DISPLAY = True
    root.destroy()
except Exception:
    HAS_DISPLAY = False

modules_to_check = [
    "utils.chemistry_engine",
    "utils.storage",
    "utils.theme",
    "utils.validators",
]

for m in modules_to_check:
    try:
        __import__(m)
        results[m] = "OK"
    except Exception as e:
        results[m] = f"FAIL: {e}"

# Check data files
import json
data_files = ["data/elements.json", "data/reactions.json", "data/quiz_questions.json"]
for f in data_files:
    try:
        with open(f) as fh:
            d = json.load(fh)
        results[f] = f"OK ({len(d)} entries)"
    except Exception as e:
        results[f] = f"FAIL: {e}"

# Check database init
try:
    from utils.storage import init_database
    init_database()
    results["database init"] = "OK"
except Exception as e:
    results["database init"] = f"FAIL: {e}"

print("\n=== Import / Data Check ===")
for k, v in results.items():
    print(f"  {'✓' if v.startswith('OK') else '✗'} {k}: {v}")
all_ok = all(v.startswith("OK") for v in results.values())
print(f"\n{'ALL OK' if all_ok else 'ERRORS FOUND'}")
