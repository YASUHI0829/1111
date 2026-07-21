import math

import pytest

from gearbox_cad_agent.calculations.involute import (
    generate_gear_profile,
    involute_parameter,
    single_tooth_polygon,
)


def radius(point: tuple[float, float]) -> float:
    return math.hypot(*point)


def test_involute_parameter_at_base_circle_is_zero() -> None:
    assert involute_parameter(20.0, 20.0) == pytest.approx(0.0)


def test_involute_parameter_rejects_invalid_radius() -> None:
    with pytest.raises(ValueError):
        involute_parameter(20.0, 19.9)


def test_tooth_polygon_reaches_expected_outside_radius() -> None:
    polygon = single_tooth_polygon(3.0, 20, flank_points=10)
    assert max(map(radius, polygon)) == pytest.approx(33.0)
    assert min(map(radius, polygon)) >= 26.25 - 1e-9


def test_full_profile_contains_one_polygon_per_tooth() -> None:
    profile = generate_gear_profile(3.0, 64)
    assert len(profile.tooth_polygons) == 64
    assert profile.pitch_radius_mm == pytest.approx(96.0)
    assert profile.outside_radius_mm == pytest.approx(99.0)


def test_rotated_teeth_preserve_radius() -> None:
    profile = generate_gear_profile(2.5, 24)
    first = profile.tooth_polygons[0]
    seventh = profile.tooth_polygons[6]
    assert [radius(point) for point in seventh] == pytest.approx(
        [radius(point) for point in first]
    )
