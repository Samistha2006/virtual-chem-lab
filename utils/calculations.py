"""
ChemLab – Additional Calculation Helpers
Re-exports from chemistry_engine for convenience.
"""
from utils.chemistry_engine import (
    parse_formula,
    calculate_molar_mass,
    ph_to_h_concentration,
    h_concentration_to_ph,
    classify_ph,
    ph_color,
    titration_endpoint_volume,
    calculate_unknown_concentration,
    titration_curve_points,
    balance_equation,
)

__all__ = [
    "parse_formula",
    "calculate_molar_mass",
    "ph_to_h_concentration",
    "h_concentration_to_ph",
    "classify_ph",
    "ph_color",
    "titration_endpoint_volume",
    "calculate_unknown_concentration",
    "titration_curve_points",
    "balance_equation",
]
