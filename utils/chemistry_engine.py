"""
ChemLab Chemistry Engine
Core scientific calculation routines used across all modules.
"""
import re
import json
import math
import os

# ── Periodic table data ──────────────────────────────────────────────────────
_DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

def _load_elements():
    path = os.path.join(_DATA_DIR, 'elements.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

ELEMENTS = _load_elements()


# ── Formula parser ───────────────────────────────────────────────────────────

def parse_formula(formula: str) -> dict:
    """
    Parse a chemical formula string into a dict of {element: count}.
    Supports nested parentheses, e.g. Ca(OH)2.
    Returns {} and raises ValueError on invalid input.
    """
    formula = formula.strip()
    if not formula:
        raise ValueError("Empty formula.")

    def _parse(s, i):
        """Recursive descent parser. Returns (element_dict, new_index)."""
        counts = {}
        n = len(s)
        while i < n:
            if s[i] == '(':
                sub, i = _parse(s, i + 1)
                if i >= n or s[i] != ')':
                    raise ValueError("Mismatched parentheses in formula.")
                i += 1  # consume ')'
                num, i = _read_number(s, i)
                for el, cnt in sub.items():
                    counts[el] = counts.get(el, 0) + cnt * num
            elif s[i] == ')':
                break
            elif s[i].isupper():
                el, i = _read_element(s, i)
                if el not in ELEMENTS:
                    raise ValueError(f"Unknown element symbol: '{el}'")
                num, i = _read_number(s, i)
                counts[el] = counts.get(el, 0) + num
            else:
                raise ValueError(f"Unexpected character '{s[i]}' in formula.")
        return counts, i

    def _read_element(s, i):
        el = s[i]
        i += 1
        while i < len(s) and s[i].islower():
            el += s[i]
            i += 1
        return el, i

    def _read_number(s, i):
        num_str = ''
        while i < len(s) and s[i].isdigit():
            num_str += s[i]
            i += 1
        return (int(num_str) if num_str else 1), i

    result, end = _parse(formula, 0)
    if end != len(formula):
        raise ValueError(f"Unexpected character at position {end}: '{formula[end]}'")
    return result


def calculate_molar_mass(formula: str):
    """
    Calculate the molar mass of a formula.
    Returns (molar_mass: float, breakdown: list of (element, count, mass_contribution)).
    """
    composition = parse_formula(formula)
    breakdown = []
    total = 0.0
    for element, count in sorted(composition.items()):
        atomic_mass = ELEMENTS[element]['atomic_mass']
        contribution = atomic_mass * count
        breakdown.append((element, count, atomic_mass, contribution))
        total += contribution
    return total, breakdown


# ── pH calculations ──────────────────────────────────────────────────────────

def ph_to_h_concentration(ph: float) -> float:
    """Return [H⁺] = 10^(-pH). Applies to idealised dilute aqueous solution at 25°C."""
    return 10 ** (-ph)


def h_concentration_to_ph(h_conc: float) -> float:
    """Return pH = -log10([H⁺])."""
    if h_conc <= 0:
        raise ValueError("[H⁺] must be positive.")
    return -math.log10(h_conc)


def classify_ph(ph: float) -> str:
    if ph < 7:
        return "Acidic"
    elif ph == 7:
        return "Neutral"
    else:
        return "Basic"


def ph_color(ph: float) -> str:
    """Return a hex colour approximating universal indicator colour for the given pH."""
    if ph < 1:   return "#FF0000"
    if ph < 2:   return "#FF1500"
    if ph < 3:   return "#FF3300"
    if ph < 4:   return "#FF6600"
    if ph < 5:   return "#FF9900"
    if ph < 6:   return "#FFCC00"
    if ph < 7:   return "#CCFF00"
    if ph < 7.5: return "#00CC00"
    if ph < 8:   return "#009900"
    if ph < 9:   return "#006600"
    if ph < 10:  return "#0066CC"
    if ph < 11:  return "#0033CC"
    if ph < 12:  return "#0000FF"
    if ph < 13:  return "#3300CC"
    return "#660099"


# ── Titration calculations ───────────────────────────────────────────────────

def titration_endpoint_volume(M_acid: float, V_acid: float, M_base: float,
                               acid_valency: int = 1, base_valency: int = 1) -> float:
    """
    Calculate the volume of base required to reach the equivalence point.
    Uses: M1*V1*n1 = M2*V2*n2  (n = valency / stoichiometric factor)
    Returns V_base in the same units as V_acid.
    """
    if M_base <= 0:
        raise ValueError("Base concentration must be greater than zero.")
    return (M_acid * V_acid * acid_valency) / (M_base * base_valency)


def calculate_unknown_concentration(M_known: float, V_known: float, V_unknown: float,
                                     known_valency: int = 1, unknown_valency: int = 1) -> float:
    """
    Calculate the concentration of the unknown solution using M1V1 = M2V2.
    """
    if V_unknown <= 0:
        raise ValueError("Volume of unknown must be greater than zero.")
    return (M_known * V_known * known_valency) / (V_unknown * unknown_valency)


def titration_curve_points(M_acid: float, V_acid: float, M_base: float,
                            steps: int = 200):
    """
    Generate (volume_of_base_added, pH) pairs for a strong acid / strong base titration curve.
    Model: assumes complete dissociation (strong acid + strong base, simplified model).
    Returns list of (vol, pH) tuples.
    """
    V_eq = titration_endpoint_volume(M_acid, V_acid, M_base)
    # Generate volumes from 0 to 1.5 × equivalence volume
    max_vol = V_eq * 1.5 if V_eq > 0 else 1.0
    points = []
    for i in range(steps + 1):
        vol_base = max_vol * i / steps
        points.append((vol_base, _strong_acid_base_ph(M_acid, V_acid, M_base, vol_base)))
    return points, V_eq


def _strong_acid_base_ph(M_acid, V_acid, M_base, vol_base):
    """pH at a given point in a strong acid–strong base titration (simplified model)."""
    moles_acid = M_acid * V_acid / 1000  # convert mL to L
    moles_base = M_base * vol_base / 1000
    total_vol_L = (V_acid + vol_base) / 1000
    if total_vol_L == 0:
        return 0.0
    excess_acid = moles_acid - moles_base
    if abs(excess_acid) < 1e-12:   # at equivalence point
        return 7.0
    if excess_acid > 0:            # excess acid
        h_conc = excess_acid / total_vol_L
        return max(0.0, -math.log10(h_conc))
    else:                          # excess base
        oh_conc = (-excess_acid) / total_vol_L
        poh = max(0.0, -math.log10(oh_conc))
        return min(14.0, 14.0 - poh)


# ── Equation balancer ────────────────────────────────────────────────────────

def parse_equation_side(side: str) -> list:
    """
    Parse one side of a chemical equation (e.g. '2H2O + CO2').
    Returns list of (formula_str, coefficient).
    """
    compounds = []
    for term in side.split('+'):
        term = term.strip()
        m = re.match(r'^(\d+)\s*([A-Z].*)$', term)
        if m:
            coeff = int(m.group(1))
            formula = m.group(2).strip()
        else:
            coeff = 1
            formula = term
        compounds.append((formula, coeff))
    return compounds


def balance_equation(equation: str):
    """
    Balance a chemical equation using linear algebra (null-space method via Gaussian elimination).
    Input: 'H2 + O2 -> H2O'  or  'H2 + O2 = H2O'
    Returns: (balanced_equation_str, reactant_coeffs, product_coeffs, element_counts)
    Raises ValueError if equation cannot be parsed or balanced.
    """
    # Normalise arrow
    for arrow in ['->', '→', '=', '=>']:
        if arrow in equation:
            parts = equation.split(arrow, 1)
            break
    else:
        raise ValueError("No reaction arrow found. Use '->' or '→' to separate reactants and products.")

    left_str, right_str = parts[0].strip(), parts[1].strip()
    reactants = parse_equation_side(left_str)
    products  = parse_equation_side(right_str)

    all_compounds = reactants + products
    n_reactants = len(reactants)

    # Collect all elements
    all_formulas = [f for f, _ in all_compounds]
    element_sets = []
    for f in all_formulas:
        element_sets.append(parse_formula(f))

    all_elements = sorted(set(el for d in element_sets for el in d.keys()))
    n_elements   = len(all_elements)
    n_compounds  = len(all_compounds)

    if n_compounds < 2:
        raise ValueError("Need at least two compounds in the equation.")

    # Build matrix: rows = elements, cols = compounds
    # Reactants are positive, products are negative
    import numpy as np
    M = np.zeros((n_elements, n_compounds), dtype=float)
    for col, (formula, _) in enumerate(all_compounds):
        composition = parse_formula(formula)
        sign = 1.0 if col < n_reactants else -1.0
        for row, el in enumerate(all_elements):
            M[row, col] = sign * composition.get(el, 0)

    # Find null space via SVD
    _, s, Vt = np.linalg.svd(M)
    # The null-space vector corresponds to the smallest singular value
    null_vec = Vt[-1]

    # Normalise to positive integers
    coeffs = _rationalise(null_vec)

    if any(c <= 0 for c in coeffs):
        # Try flipping sign
        coeffs = [-c for c in coeffs]
    if any(c <= 0 for c in coeffs):
        raise ValueError("Could not find positive integer coefficients. Check the equation.")

    r_coeffs = coeffs[:n_reactants]
    p_coeffs = coeffs[n_reactants:]

    # Verify balance — allow small floating-point rounding tolerance
    for row, el in enumerate(all_elements):
        lhs = sum(r_coeffs[i] * element_sets[i].get(el, 0) for i in range(n_reactants))
        rhs = sum(p_coeffs[i] * element_sets[n_reactants + i].get(el, 0) for i in range(len(products)))
        rel_err = abs(lhs - rhs) / max(abs(lhs), abs(rhs), 1)
        if rel_err > 0.01:   # allow up to 1% relative error from float rounding
            raise ValueError(f"Balancing failed: atom count mismatch for {el} ({lhs} vs {rhs}).")

    # Build human-readable equation
    def _term(coeff, formula):
        return f"{coeff}{formula}" if coeff != 1 else formula

    lhs_str = ' + '.join(_term(r_coeffs[i], reactants[i][0]) for i in range(n_reactants))
    rhs_str = ' + '.join(_term(p_coeffs[i], products[i][0]) for i in range(len(products)))
    balanced = f"{lhs_str} → {rhs_str}"

    # Element counts for display
    element_counts = []
    for el in all_elements:
        lhs_count = sum(r_coeffs[i] * element_sets[i].get(el, 0) for i in range(n_reactants))
        rhs_count = sum(p_coeffs[i] * element_sets[n_reactants + i].get(el, 0) for i in range(len(products)))
        element_counts.append((el, int(round(lhs_count)), int(round(rhs_count))))

    return balanced, [int(c) for c in r_coeffs], [int(c) for c in p_coeffs], element_counts


def _rationalise(vec, max_denom=50):
    """
    Convert a float null-space vector to the smallest positive integers.
    Strategy: scale so the smallest absolute nonzero component is ~1,
    then round each component and reduce by GCD.
    """
    from math import gcd
    # Filter near-zero values
    abs_vals = [abs(v) for v in vec if abs(v) > 1e-9]
    if not abs_vals:
        raise ValueError("Zero vector encountered during balancing.")
    # Scale by the smallest component so values cluster near small integers
    scale = min(abs_vals)
    scaled = [v / scale for v in vec]

    # Try multipliers 1..max_denom to find one that makes all values nearly integer
    best_ints = None
    best_err  = float('inf')
    for mult in range(1, max_denom + 1):
        candidate = [round(v * mult) for v in scaled]
        err = sum((v * mult - r) ** 2 for v, r in zip(scaled, candidate))
        if err < best_err:
            best_err  = err
            best_ints = candidate
        if best_err < 1e-6:
            break

    if best_ints is None or all(v == 0 for v in best_ints):
        raise ValueError("Could not rationalise null-space vector.")

    # Reduce by GCD
    g = best_ints[0]
    for v in best_ints[1:]:
        g = gcd(g, abs(v))
    if g == 0:
        g = 1
    return [v // g for v in best_ints]
