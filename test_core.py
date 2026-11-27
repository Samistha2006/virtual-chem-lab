"""Quick headless tests for ChemLab core logic."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

results = []

# ── Chemistry engine ──────────────────────────────────────────────────────────
from utils.chemistry_engine import (
    calculate_molar_mass, balance_equation,
    titration_endpoint_volume, ph_to_h_concentration, classify_ph
)

def check(label, actual, expected, tol=0.01):
    ok = abs(actual - expected) <= tol
    status = "PASS" if ok else "FAIL"
    results.append(f"[{status}] {label}: got {actual}, expected {expected}")
    return ok

def check_str(label, actual, expected):
    ok = (actual == expected)
    status = "PASS" if ok else "FAIL"
    results.append(f"[{status}] {label}: got '{actual}', expected '{expected}'")
    return ok

# Molar masses
m1, _ = calculate_molar_mass("H2O");        check("M(H2O)",        m1, 18.015, 0.01)
m2, _ = calculate_molar_mass("Ca(OH)2");    check("M(Ca(OH)2)",    m2, 74.093, 0.01)
m3, _ = calculate_molar_mass("C6H12O6");    check("M(C6H12O6)",    m3, 180.156, 0.01)
m4, _ = calculate_molar_mass("Al2(SO4)3");  check("M(Al2(SO4)3)",  m4, 342.147, 0.01)
m5, _ = calculate_molar_mass("NaCl");       check("M(NaCl)",       m5, 58.44, 0.01)

# Equation balancing
eq1, _, _, _ = balance_equation("H2 + O2 -> H2O")
check_str("Balance H2+O2", eq1, "2H2 + O2 → 2H2O")

eq2, _, _, _ = balance_equation("Fe + O2 -> Fe2O3")
check_str("Balance Fe+O2", eq2, "4Fe + 3O2 → 2Fe2O3")

eq3, _, _, _ = balance_equation("C3H8 + O2 -> CO2 + H2O")
check_str("Balance C3H8", eq3, "C3H8 + 5O2 → 3CO2 + 4H2O")

# Titration
veq = titration_endpoint_volume(0.1, 25.0, 0.1)
check("Titration V_eq (1:1)", veq, 25.0)

veq2 = titration_endpoint_volume(0.1, 25.0, 0.1, acid_valency=2, base_valency=1)
check("Titration V_eq (H2SO4 2:1)", veq2, 50.0)

# pH
h = ph_to_h_concentration(3.0)
check("[H+] at pH 3", h, 1e-3, 1e-10)

check_str("classify pH 3", classify_ph(3.0), "Acidic")
check_str("classify pH 7", classify_ph(7.0), "Neutral")
check_str("classify pH 10", classify_ph(10.0), "Basic")

# ── Storage ───────────────────────────────────────────────────────────────────
from utils.storage import (init_database, save_notebook_entry,
                           get_all_notebook_entries, get_notebook_entry,
                           log_experiment, get_experiment_count)
init_database()

eid = save_notebook_entry({
    "title": "Test Titration", "date": "01/01/2025",
    "objective": "Test objective", "conclusion": "Test conclusion"
})
results.append(f"[PASS] Notebook save returned id={eid}" if eid > 0 else "[FAIL] Notebook save failed")

entry = get_notebook_entry(eid)
ok = entry.get("title") == "Test Titration"
results.append(f"[{'PASS' if ok else 'FAIL'}] Notebook load: title='{entry.get('title')}'")

log_experiment("Test", "pH exp", {"pH": 7.0}, "Neutral")
cnt = get_experiment_count()
results.append(f"[PASS] Experiment log count={cnt}" if cnt >= 1 else f"[FAIL] Count={cnt}")

# ── Print summary ─────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("ChemLab Core Tests")
print("="*60)
for r in results:
    print(r)
passed = sum(1 for r in results if r.startswith("[PASS]"))
total  = len(results)
print("="*60)
print(f"Results: {passed}/{total} passed")
if passed == total:
    print("ALL TESTS PASSED ✓")
else:
    print(f"FAILURES: {total - passed}")
