"""Length unit conversion for print layouts."""

from __future__ import annotations

# Millimeters per unit. Points and picas are PostScript/DTP units
# (72 pt = 6 pc = 1 inch). Pixels depend on the resolution.
_MM_PER_UNIT: dict[str, float] = {
    "mm": 1.0,
    "cm": 10.0,
    "in": 25.4,
    "pt": 25.4 / 72,
    "pc": 25.4 / 6,
}

_ALIASES = {
    "millimeter": "mm", "millimeters": "mm",
    "centimeter": "cm", "centimeters": "cm",
    "inch": "in", "inches": "in", '"': "in",
    "point": "pt", "points": "pt",
    "pica": "pc", "picas": "pc",
    "pixel": "px", "pixels": "px",
}

UNITS = (*_MM_PER_UNIT, "px")


def _unit(name: str) -> str:
    key = name.strip().lower()
    key = _ALIASES.get(key, key)
    if key not in UNITS:
        raise ValueError(f"Unknown unit '{name}'. Choose from: {', '.join(UNITS)}")
    return key


def convert_length(value: float, from_unit: str, to_unit: str, dpi: float | None = None) -> dict:
    """Convert a length between mm, cm, in, pt, pc, and px.

    Args:
        value: The length to convert (must not be negative).
        from_unit: Source unit.
        to_unit: Target unit.
        dpi: Resolution, required when either unit is ``px``.

    Returns:
        Dict with the converted value and the same length in every other unit
        (pixels only when a dpi is given).

    Raises:
        ValueError: On a negative value, unknown unit, or missing/invalid dpi.
    """
    if value < 0:
        raise ValueError(f"value must not be negative, got {value}")
    src, dst = _unit(from_unit), _unit(to_unit)
    if "px" in (src, dst) and dpi is None:
        raise ValueError("dpi is required to convert to or from px")
    if dpi is not None and dpi <= 0:
        raise ValueError(f"dpi must be positive, got {dpi}")

    mm = value * 25.4 / dpi if src == "px" else value * _MM_PER_UNIT[src]

    def to(unit: str) -> float:
        return mm / 25.4 * dpi if unit == "px" else mm / _MM_PER_UNIT[unit]

    all_units = {u: round(to(u), 4) for u in _MM_PER_UNIT}
    if dpi is not None:
        all_units["px"] = round(to("px"), 2)

    return {
        "value": value,
        "from_unit": src,
        "to_unit": dst,
        "result": round(to(dst), 4),
        "dpi": dpi,
        "all_units": all_units,
    }
