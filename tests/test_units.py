"""Tests for length unit conversion."""

import pytest

from mcp_print.tools.units import convert_length


class TestConvertLength:
    def test_inch_to_mm(self) -> None:
        assert convert_length(1, "in", "mm")["result"] == 25.4

    def test_points_per_inch(self) -> None:
        assert convert_length(1, "in", "pt")["result"] == 72
        assert convert_length(1, "in", "pc")["result"] == 6

    def test_a4_width_in_points(self) -> None:
        assert convert_length(210, "mm", "pt")["result"] == pytest.approx(595.2756, abs=1e-4)

    def test_pixels_need_dpi(self) -> None:
        with pytest.raises(ValueError, match="dpi"):
            convert_length(100, "mm", "px")

    def test_mm_to_px_at_300_dpi(self) -> None:
        assert convert_length(25.4, "mm", "px", dpi=300)["result"] == 300

    def test_px_to_mm(self) -> None:
        assert convert_length(2480, "px", "mm", dpi=300)["result"] == pytest.approx(209.97, abs=0.01)

    def test_aliases(self) -> None:
        result = convert_length(2, "inches", "Points")
        assert (result["from_unit"], result["to_unit"]) == ("in", "pt")

    def test_all_units_listed(self) -> None:
        result = convert_length(10, "mm", "cm")
        assert set(result["all_units"]) == {"mm", "cm", "in", "pt", "pc"}
        assert "px" in convert_length(10, "mm", "cm", dpi=300)["all_units"]

    def test_zero(self) -> None:
        assert convert_length(0, "mm", "in")["result"] == 0

    @pytest.mark.parametrize(
        "args",
        [(-1, "mm", "in", None), (1, "yard", "mm", None), (1, "mm", "px", 0)],
    )
    def test_invalid(self, args: tuple) -> None:
        with pytest.raises(ValueError):
            convert_length(*args)
