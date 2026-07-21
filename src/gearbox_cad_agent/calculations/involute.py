from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

Point2D = tuple[float, float]


@dataclass(frozen=True, slots=True)
class GearProfile:
    root_radius_mm: float
    pitch_radius_mm: float
    base_radius_mm: float
    outside_radius_mm: float
    tooth_polygons: tuple[tuple[Point2D, ...], ...]


def rotate(point: Point2D, angle_rad: float) -> Point2D:
    x, y = point
    c = math.cos(angle_rad)
    s = math.sin(angle_rad)
    return x * c - y * s, x * s + y * c


def involute_parameter(base_radius: float, radius: float) -> float:
    if base_radius <= 0:
        raise ValueError("base_radius must be positive")
    if radius < base_radius:
        raise ValueError("radius must not be smaller than base_radius")
    return math.sqrt(max(0.0, (radius / base_radius) ** 2 - 1.0))


def involute_polar_angle(parameter: float) -> float:
    return parameter - math.atan(parameter)


def _polar(radius: float, angle: float) -> Point2D:
    return radius * math.cos(angle), radius * math.sin(angle)


def _signed_area(points: Iterable[Point2D]) -> float:
    pts = tuple(points)
    return 0.5 * sum(
        x1 * y2 - x2 * y1
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1], strict=True)
    )


def single_tooth_polygon(
    module_mm: float,
    teeth: int,
    pressure_angle_deg: float = 20.0,
    flank_points: int = 12,
    tip_arc_points: int = 7,
) -> tuple[Point2D, ...]:
    if module_mm <= 0:
        raise ValueError("module_mm must be positive")
    if teeth < 6:
        raise ValueError("teeth must be >= 6")
    if flank_points < 3 or tip_arc_points < 2:
        raise ValueError("not enough profile points")

    alpha = math.radians(pressure_angle_deg)
    pitch_radius = module_mm * teeth / 2.0
    base_radius = pitch_radius * math.cos(alpha)
    outside_radius = pitch_radius + module_mm
    root_radius = max(module_mm, pitch_radius - 1.25 * module_mm)
    start_radius = max(root_radius, base_radius)

    pitch_parameter = involute_parameter(base_radius, pitch_radius)
    pitch_involute_angle = involute_polar_angle(pitch_parameter)
    half_tooth_angle = math.pi / (2.0 * teeth)
    rotation_offset = half_tooth_angle - pitch_involute_angle

    radii = [
        start_radius + (outside_radius - start_radius) * i / (flank_points - 1)
        for i in range(flank_points)
    ]
    upper: list[Point2D] = []
    for radius in radii:
        if radius < base_radius:
            polar_angle = rotation_offset
        else:
            parameter = involute_parameter(base_radius, radius)
            polar_angle = rotation_offset + involute_polar_angle(parameter)
        upper.append(_polar(radius, polar_angle))

    lower = [(x, -y) for x, y in upper]
    lower_root_angle = math.atan2(lower[0][1], lower[0][0])
    upper_root_angle = math.atan2(upper[0][1], upper[0][0])
    lower_tip_angle = math.atan2(lower[-1][1], lower[-1][0])
    upper_tip_angle = math.atan2(upper[-1][1], upper[-1][0])

    lower_root = _polar(root_radius, lower_root_angle)
    upper_root = _polar(root_radius, upper_root_angle)
    tip_arc = [
        _polar(
            outside_radius,
            lower_tip_angle + (upper_tip_angle - lower_tip_angle) * i / (tip_arc_points - 1),
        )
        for i in range(tip_arc_points)
    ]

    polygon = [lower_root, *lower, *tip_arc[1:-1], *reversed(upper), upper_root]
    if _signed_area(polygon) < 0:
        polygon.reverse()
    return tuple(polygon)


def generate_gear_profile(
    module_mm: float,
    teeth: int,
    pressure_angle_deg: float = 20.0,
    flank_points: int = 12,
) -> GearProfile:
    pitch_radius = module_mm * teeth / 2.0
    alpha = math.radians(pressure_angle_deg)
    base_radius = pitch_radius * math.cos(alpha)
    outside_radius = pitch_radius + module_mm
    root_radius = max(module_mm, pitch_radius - 1.25 * module_mm)
    tooth = single_tooth_polygon(module_mm, teeth, pressure_angle_deg, flank_points)
    polygons = tuple(
        tuple(rotate(point, 2.0 * math.pi * index / teeth) for point in tooth)
        for index in range(teeth)
    )
    return GearProfile(
        root_radius_mm=root_radius,
        pitch_radius_mm=pitch_radius,
        base_radius_mm=base_radius,
        outside_radius_mm=outside_radius,
        tooth_polygons=polygons,
    )
