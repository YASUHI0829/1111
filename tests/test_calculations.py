import pytest

from gearbox_cad_agent import DesignRequest, design_single_stage_gearbox


def test_reference_case() -> None:
    result = design_single_stage_gearbox(
        DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2, service_factor=1.2)
    )
    assert result.geometry.pinion_teeth == 20
    assert result.geometry.gear_teeth == 64
    assert result.geometry.actual_ratio == pytest.approx(3.2)
    assert result.geometry.module_mm == pytest.approx(3.0)
    assert result.geometry.center_distance_mm == pytest.approx(126.0)
    assert result.shafts.input_shaft_diameter_mm == pytest.approx(24.0)
    assert result.shafts.output_shaft_diameter_mm == pytest.approx(34.0)


def test_invalid_ratio_is_rejected() -> None:
    with pytest.raises(ValueError):
        design_single_stage_gearbox(
            DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=12.0)
        )
