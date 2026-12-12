"""Tests for effective image resolution."""

import pytest

from mcp_print.tools.resolution import image_resolution


class TestImageResolution:
    def test_exact_300_ppi_passes(self) -> None:
        # 2480 px across 210 mm (A4 width) is 300 PPI.
        result = image_resolution(2480, 3508, placed_width_mm=210, placed_height_mm=297)
        assert result["effective_ppi"]["min"] == pytest.approx(300, abs=0.5)
        assert result["status"] == "pass"
        assert result["distorted"] is False

    def test_upscaled_image_fails(self) -> None:
        result = image_resolution(800, 600, placed_width_mm=210)
        assert result["effective_ppi"]["min"] < 225
        assert result["status"] == "fail"

    def test_warning_band(self) -> None:
        # 250 PPI is between 75% and 100% of the offset minimum.
        width_mm = 1000 / 250 * 25.4
        result = image_resolution(1000, 1000, placed_width_mm=width_mm)
        assert result["status"] == "warning"

    def test_digital_has_lower_minimum(self) -> None:
        result = image_resolution(1000, 1000, placed_width_mm=1000 / 200 * 25.4, target_method="digital")
        assert result["required_ppi"] == 150
        assert result["status"] == "pass"

    def test_height_only_keeps_aspect_ratio(self) -> None:
        result = image_resolution(3000, 2000, placed_height_mm=100)
        assert result["placed_size_mm"]["width"] == pytest.approx(150, abs=0.01)
        assert result["distorted"] is False

    def test_stretched_placement_is_flagged(self) -> None:
        result = image_resolution(3000, 2000, placed_width_mm=100, placed_height_mm=100)
        assert result["distorted"] is True
        assert "stretched" in result["message"]

    def test_max_size_at_required_ppi(self) -> None:
        result = image_resolution(3000, 1500, placed_width_mm=100)
        assert result["max_size_mm"]["width"] == pytest.approx(254.0, abs=0.1)
        assert result["max_size_mm"]["height"] == pytest.approx(127.0, abs=0.1)

    @pytest.mark.parametrize(
        "kwargs",
        [
            {"pixel_width": 0, "pixel_height": 100, "placed_width_mm": 10},
            {"pixel_width": 100, "pixel_height": 100},
            {"pixel_width": 100, "pixel_height": 100, "placed_width_mm": -5},
            {"pixel_width": 100, "pixel_height": 100, "placed_width_mm": 10, "target_method": "inkjet"},
        ],
    )
    def test_invalid_input(self, kwargs: dict) -> None:
        with pytest.raises(ValueError):
            image_resolution(**kwargs)
