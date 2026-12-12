"""Tests for standard paper sizes."""

import pytest

from mcp_print.tools.papersize import PAPER_SIZES, identify_paper_size, paper_size


class TestSeries:
    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("A0", (841, 1189)),
            ("A4", (210, 297)),
            ("A6", (105, 148)),
            ("A10", (26, 37)),
            ("B5", (176, 250)),
            ("C4", (229, 324)),
            ("C6", (114, 162)),
            ("SRA3", (320, 450)),
            ("RA2", (430, 610)),
        ],
    )
    def test_iso_values(self, name: str, expected: tuple[int, int]) -> None:
        assert PAPER_SIZES[name] == expected

    def test_letter_in_mm(self) -> None:
        assert PAPER_SIZES["LETTER"] == (215.9, 279.4)


class TestPaperSize:
    def test_a4_points(self) -> None:
        result = paper_size("A4")
        assert result["trim"]["points"]["width"] == pytest.approx(595.28, abs=0.01)
        assert result["trim"]["points"]["height"] == pytest.approx(841.89, abs=0.01)

    def test_name_is_case_and_space_insensitive(self) -> None:
        assert paper_size("half letter")["name"] == "HALF_LETTER"
        assert paper_size("a5")["name"] == "A5"

    def test_alias(self) -> None:
        assert paper_size("Ledger")["name"] == "TABLOID"

    def test_landscape_swaps_sides(self) -> None:
        result = paper_size("A4", orientation="landscape")
        assert result["trim"]["mm"] == {"width": 297, "height": 210}

    def test_bleed(self) -> None:
        result = paper_size("A4", bleed_mm=3)
        assert result["with_bleed"]["mm"] == {"width": 216, "height": 303}

    def test_no_bleed_key_without_bleed(self) -> None:
        assert "with_bleed" not in paper_size("A4")

    @pytest.mark.parametrize(
        "kwargs",
        [{"name": "A11"}, {"name": "A4", "orientation": "square"}, {"name": "A4", "bleed_mm": -1}],
    )
    def test_invalid(self, kwargs: dict) -> None:
        with pytest.raises(ValueError):
            paper_size(**kwargs)


class TestIdentify:
    def test_exact_match_either_orientation(self) -> None:
        assert identify_paper_size(297, 210)["closest"] == "A4"
        assert identify_paper_size(297, 210)["match"] is True

    def test_letter_from_inches(self) -> None:
        assert identify_paper_size(8.5 * 25.4, 11 * 25.4)["closest"] == "LETTER"

    def test_no_match_outside_tolerance(self) -> None:
        result = identify_paper_size(200, 200)
        assert result["match"] is False

    def test_invalid(self) -> None:
        with pytest.raises(ValueError):
            identify_paper_size(0, 100)
