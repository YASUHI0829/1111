import math

import pytest

from gearbox_cad_agent import DesignRequest, MaterialSpec, design_single_stage_gearbox


def reference_request(**overrides):
    values = {
        "power_kw": 5.5,
        "input_speed_rpm": 960,
        "target_ratio": 3.2,
        "service_factor": 1.2,
        "target_life_hours": 12_000,
    }
    values.update(overrides)
    return DesignRequest(**values)


def test_reference_case() -> None:
    result = design_single_stage_gearbox(reference_request())
    assert (result.geometry.pinion_teeth, result.geometry.gear_teeth) == (20, 64)
    assert result.geometry.actual_ratio == pytest.approx(3.2)
    assert result.geometry.module_mm == pytest.approx(3.0)
    assert result.geometry.center_distance_mm == pytest.approx(126.0)
    assert result.loads.tangential_force_n == pytest.approx(2188.5417, rel=1e-5)
    assert result.strength.pinion_bending_safety > 1.35
    assert result.shafts.input_shaft_diameter_mm == pytest.approx(24.0)
    assert result.shafts.output_shaft_diameter_mm == pytest.approx(30.0)


def test_kinematics_and_force_balance() -> None:
    result = design_single_stage_gearbox(reference_request())
    assert result.output_speed_rpm == pytest.approx(300.0)
    assert result.output_torque_nm == pytest.approx(
        result.input_torque_nm * 3.2 * 0.96
    )
    alpha = math.radians(result.geometry.pressure_angle_deg)
    assert result.loads.radial_force_n == pytest.approx(
        result.loads.tangential_force_n * math.tan(alpha)
    )
    assert result.loads.normal_force_n == pytest.approx(
        result.loads.tangential_force_n / math.cos(alpha)
    )


def test_higher_required_safety_increases_or_preserves_module() -> None:
    baseline = design_single_stage_gearbox(reference_request(desired_bending_safety=1.2))
    conservative = design_single_stage_gearbox(reference_request(desired_bending_safety=2.0))
    assert conservative.geometry.module_mm >= baseline.geometry.module_mm
    assert conservative.strength.pinion_bending_safety >= 2.0


def test_weaker_material_requires_larger_module() -> None:
    weak = MaterialSpec(allowable_bending_mpa=260.0)
    baseline = design_single_stage_gearbox(reference_request())
    result = design_single_stage_gearbox(
        reference_request(pinion_material=weak, gear_material=weak)
    )
    assert result.geometry.module_mm > baseline.geometry.module_mm


def test_bearing_capacity_grows_with_life() -> None:
    short_life = design_single_stage_gearbox(reference_request(target_life_hours=2_000))
    long_life = design_single_stage_gearbox(reference_request(target_life_hours=16_000))
    assert (
        long_life.bearings.input_required_dynamic_capacity_n
        > short_life.bearings.input_required_dynamic_capacity_n
    )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("power_kw", 0),
        ("input_speed_rpm", 0),
        ("target_ratio", 12),
        ("service_factor", 0.8),
        ("efficiency", 1.2),
        ("shaft_bearing_span_mm", 0),
    ],
)
def test_invalid_inputs_are_rejected(field: str, value: float) -> None:
    request = reference_request(**{field: value})
    with pytest.raises(ValueError):
        design_single_stage_gearbox(request)


def test_helical_mode_fails_explicitly() -> None:
    with pytest.raises(NotImplementedError):
        design_single_stage_gearbox(reference_request(gear_type="helical"))
