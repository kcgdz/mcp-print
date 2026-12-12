"""Effective image resolution (PPI) at a placed size."""

from __future__ import annotations

from mcp_print.tools.preflight import _MIN_DPI

_MM_PER_INCH = 25.4


def image_resolution(
    pixel_width: int,
    pixel_height: int,
    placed_width_mm: float | None = None,
    placed_height_mm: float | None = None,
    target_method: str = "offset",
) -> dict:
    """Compute the effective PPI of a raster image at its placed size.

    Scaling an image up in a layout lowers its effective resolution. This
    reports the effective PPI on each axis, compares the lower one against the
    minimum for the print method, and gives the largest size the image can be
    placed at while still meeting that minimum.

    Provide at least one of ``placed_width_mm`` / ``placed_height_mm``. When only
    one is given, the other follows the image's aspect ratio.

    Args:
        pixel_width: Image width in pixels.
        pixel_height: Image height in pixels.
        placed_width_mm: Width the image occupies in the layout, in millimeters.
        placed_height_mm: Height the image occupies in the layout, in millimeters.
        target_method: Print method (offset, digital, flexo, gravure, screen).

    Returns:
        Dict with effective_ppi (x, y, min), scale_percent, required_ppi,
        status (pass / warning / fail), max_size_mm at the required PPI, and a
        message.

    Raises:
        ValueError: On non-positive dimensions or an unknown print method.
    """
    if pixel_width <= 0 or pixel_height <= 0:
        raise ValueError("pixel_width and pixel_height must be positive")
    method = target_method.lower()
    if method not in _MIN_DPI:
        raise ValueError(
            f"Unknown target_method '{target_method}'. Choose from: {', '.join(_MIN_DPI)}"
        )
    if placed_width_mm is None and placed_height_mm is None:
        raise ValueError("Provide placed_width_mm, placed_height_mm, or both")
    for label, value in (("placed_width_mm", placed_width_mm), ("placed_height_mm", placed_height_mm)):
        if value is not None and value <= 0:
            raise ValueError(f"{label} must be positive, got {value}")

    if placed_width_mm is None:
        placed_width_mm = placed_height_mm * pixel_width / pixel_height
    if placed_height_mm is None:
        placed_height_mm = placed_width_mm * pixel_height / pixel_width

    ppi_x = pixel_width / (placed_width_mm / _MM_PER_INCH)
    ppi_y = pixel_height / (placed_height_mm / _MM_PER_INCH)
    effective = min(ppi_x, ppi_y)
    required = _MIN_DPI[method]

    # Distortion: the image is stretched differently on the two axes.
    distorted = abs(ppi_x - ppi_y) / max(ppi_x, ppi_y) > 0.01

    # Compare whole PPI so canonical sizes (2480 px across A4 = 299.96) pass.
    if round(effective) >= required:
        status = "pass"
        message = f"{effective:.0f} PPI meets the {required} PPI minimum for {method}."
    elif round(effective) >= required * 0.75:
        status = "warning"
        message = (
            f"{effective:.0f} PPI is below the {required} PPI recommended for {method}; "
            "fine detail may look soft."
        )
    else:
        status = "fail"
        message = (
            f"{effective:.0f} PPI is well below the {required} PPI minimum for {method}; "
            "use a higher-resolution image or place it smaller."
        )
    if distorted:
        message += " The placed size does not match the image's aspect ratio, so it is stretched."

    return {
        "pixel_size": {"width": pixel_width, "height": pixel_height},
        "placed_size_mm": {"width": round(placed_width_mm, 2), "height": round(placed_height_mm, 2)},
        "effective_ppi": {"x": round(ppi_x, 1), "y": round(ppi_y, 1), "min": round(effective, 1)},
        "target_method": method,
        "required_ppi": required,
        "status": status,
        "distorted": distorted,
        "max_size_mm": {
            "width": round(pixel_width / required * _MM_PER_INCH, 1),
            "height": round(pixel_height / required * _MM_PER_INCH, 1),
        },
        "message": message,
    }
