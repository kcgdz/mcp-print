"""Standard paper sizes (ISO 216 / ISO 269 / ISO 217 and North American)."""

from __future__ import annotations

import re

_MM_PER_INCH = 25.4
_PT_PER_INCH = 72.0


def _iso_series(prefix: str, width: int, height: int, count: int = 11) -> dict[str, tuple[float, float]]:
    """Build an ISO series by halving the long side (rounded down) at each step."""
    sizes: dict[str, tuple[float, float]] = {}
    w, h = width, height
    for i in range(count):
        sizes[f"{prefix}{i}"] = (float(w), float(h))
        w, h = h // 2, w
    return sizes


def _build_sizes() -> dict[str, tuple[float, float]]:
    sizes: dict[str, tuple[float, float]] = {}
    sizes.update(_iso_series("A", 841, 1189))
    sizes.update(_iso_series("B", 1000, 1414))
    sizes.update(_iso_series("C", 917, 1297))
    sizes.update(_iso_series("RA", 860, 1220, count=5))
    sizes.update(_iso_series("SRA", 900, 1280, count=5))
    # North American sizes, defined in inches.
    for name, (w_in, h_in) in {
        "LETTER": (8.5, 11.0),
        "LEGAL": (8.5, 14.0),
        "TABLOID": (11.0, 17.0),
        "EXECUTIVE": (7.25, 10.5),
        "HALF_LETTER": (5.5, 8.5),
    }.items():
        sizes[name] = (round(w_in * _MM_PER_INCH, 1), round(h_in * _MM_PER_INCH, 1))
    return sizes


PAPER_SIZES: dict[str, tuple[float, float]] = _build_sizes()

_ALIASES = {"LEDGER": "TABLOID", "STATEMENT": "HALF_LETTER", "US_LETTER": "LETTER", "US_LEGAL": "LEGAL"}


def _normalize(name: str) -> str:
    key = re.sub(r"[\s\-]+", "_", name.strip().upper())
    return _ALIASES.get(key, key)


def _dims(width_mm: float, height_mm: float) -> dict:
    return {
        "mm": {"width": round(width_mm, 1), "height": round(height_mm, 1)},
        "inches": {
            "width": round(width_mm / _MM_PER_INCH, 3),
            "height": round(height_mm / _MM_PER_INCH, 3),
        },
        "points": {
            "width": round(width_mm / _MM_PER_INCH * _PT_PER_INCH, 2),
            "height": round(height_mm / _MM_PER_INCH * _PT_PER_INCH, 2),
        },
    }


def paper_size(name: str, orientation: str = "portrait", bleed_mm: float = 0.0) -> dict:
    """Return the dimensions of a named paper size.

    Args:
        name: Size name such as ``A4``, ``B5``, ``C6``, ``SRA3``, ``Letter``,
            ``Legal``, ``Tabloid`` (``Ledger``), ``Executive``, ``Half Letter``.
        orientation: ``portrait`` (default) or ``landscape``.
        bleed_mm: Bleed added on every side for the document size (default 0).

    Returns:
        Dict with the trim size and, when bleed is given, the size including
        bleed — each in millimeters, inches, and PostScript points.

    Raises:
        ValueError: On an unknown name, orientation, or negative bleed.
    """
    key = _normalize(name)
    if key not in PAPER_SIZES:
        raise ValueError(
            f"Unknown paper size '{name}'. Known sizes: {', '.join(PAPER_SIZES)}"
        )
    orient = orientation.lower()
    if orient not in ("portrait", "landscape"):
        raise ValueError("orientation must be 'portrait' or 'landscape'")
    if bleed_mm < 0:
        raise ValueError(f"bleed_mm must not be negative, got {bleed_mm}")

    w, h = PAPER_SIZES[key]
    if orient == "landscape":
        w, h = h, w

    result = {"name": key, "orientation": orient, "trim": _dims(w, h)}
    if bleed_mm:
        result["bleed_mm"] = bleed_mm
        result["with_bleed"] = _dims(w + 2 * bleed_mm, h + 2 * bleed_mm)
    return result


def identify_paper_size(width_mm: float, height_mm: float, tolerance_mm: float = 2.0) -> dict:
    """Find the named paper size that matches given dimensions.

    Orientation does not matter. Returns the closest size and whether it falls
    within the tolerance on both sides.

    Raises:
        ValueError: On non-positive dimensions or negative tolerance.
    """
    if width_mm <= 0 or height_mm <= 0:
        raise ValueError("width_mm and height_mm must be positive")
    if tolerance_mm < 0:
        raise ValueError("tolerance_mm must not be negative")
    short, long_ = sorted((width_mm, height_mm))
    best, best_err = "", float("inf")
    for key, (w, h) in PAPER_SIZES.items():
        err = max(abs(short - w), abs(long_ - h))
        if err < best_err:
            best, best_err = key, err
    return {
        "closest": best,
        "difference_mm": round(best_err, 1),
        "match": best_err <= tolerance_mm,
        "closest_size_mm": {"width": PAPER_SIZES[best][0], "height": PAPER_SIZES[best][1]},
    }
