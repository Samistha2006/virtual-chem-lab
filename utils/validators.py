"""
ChemLab Input Validators
"""


def validate_float(value: str, name: str = "Value", min_val: float = None, max_val: float = None) -> float:
    """Parse and validate a float from a string input."""
    try:
        v = float(value.strip())
    except (ValueError, AttributeError):
        raise ValueError(f"{name} must be a valid number.")
    if min_val is not None and v < min_val:
        raise ValueError(f"{name} must be ≥ {min_val}.")
    if max_val is not None and v > max_val:
        raise ValueError(f"{name} must be ≤ {max_val}.")
    return v


def validate_positive_float(value: str, name: str = "Value") -> float:
    return validate_float(value, name, min_val=1e-9)


def validate_ph(value: str) -> float:
    return validate_float(value, "pH", min_val=0.0, max_val=14.0)


def validate_non_empty(value: str, name: str = "Field") -> str:
    if not value or not value.strip():
        raise ValueError(f"{name} cannot be empty.")
    return value.strip()
