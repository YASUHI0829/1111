from __future__ import annotations

import math
from dataclasses import replace

from gearbox_cad_agent.audit.rules import run_preliminary_audit
from gearbox_cad_agent.domain.models import (
    DesignRequest,
    DesignResult,
    GearGeometry,
    ShaftEstimate,
)

STANDARD_MODULES_MM = (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0)


def _select_tooth_pair(target_ratio: float, min_pinion_teeth: int = 18) -> tuple[int, int]:
    best: tuple[float, int, int] | None = None
    for z1 in range(min_pinion_teeth, 41):
        z2 = round(target_ratio * z1)
        if not 20 <= z2 <= 160:
            continue
        actual = z2 / z1
        score = abs(actual - target_ratio) + 0.0005 * (z1 + z2)
        candidate = (score, z1, z2)
        if best is None or candidate < best:
            best = candidate
    if best is None:
        raise ValueError("no feasible tooth pair found")
    return best[1], best[2]


def _select_preliminary_module(design_torque_nm: float) -> float:
    # Architecture-validation heuristic only. Replace with standard-compliant
    # contact/bending strength sizing in M1.
    target = max(1.0, 0.72 * design_torque_nm ** (1.0 / 3.0))
    return next((m for m in STANDARD_MODULES_MM if m >= target), STANDARD_MODULES_MM[-1])


def _estimate_shaft_diameter(torque_nm: float, allowable_shear_mpa: float = 30.0) -> float:
    torque_nmm = torque_nm * 1000.0
    diameter = (16.0 * torque_nmm / (math.pi * allowable_shear_mpa)) ** (1.0 / 3.0)
    return math.ceil(diameter / 2.0) * 2.0


def design_single_stage_gearbox(request: DesignRequest) -> DesignResult:
    request.validate()

    design_power_kw = request.power_kw * request.service_factor
    input_torque_nm = 9550.0 * design_power_kw / request.input_speed_rpm
    output_speed_rpm = request.input_speed_rpm / request.target_ratio
    output_torque_nm = input_torque_nm * request.target_ratio * request.efficiency

    z1, z2 = _select_tooth_pair(request.target_ratio)
    actual_ratio = z2 / z1
    module_mm = _select_preliminary_module(input_torque_nm)
    d1 = module_mm * z1
    d2 = module_mm * z2
    center_distance = (d1 + d2) / 2.0
    face_width = round(10.0 * module_mm, 1)

    geometry = GearGeometry(
        module_mm=module_mm,
        pinion_teeth=z1,
        gear_teeth=z2,
        actual_ratio=actual_ratio,
        pinion_pitch_diameter_mm=d1,
        gear_pitch_diameter_mm=d2,
        center_distance_mm=center_distance,
        face_width_mm=face_width,
    )
    shafts = ShaftEstimate(
        input_shaft_diameter_mm=_estimate_shaft_diameter(input_torque_nm),
        output_shaft_diameter_mm=_estimate_shaft_diameter(output_torque_nm),
        assumed_allowable_shear_mpa=30.0,
    )

    result = DesignResult(
        output_speed_rpm=output_speed_rpm,
        input_torque_nm=input_torque_nm,
        output_torque_nm=output_torque_nm,
        geometry=geometry,
        shafts=shafts,
        assumptions=(
            "The current module sizing is a preliminary heuristic, not an ISO/GB/JIS strength check.",
            "Shaft diameters are torsion-only estimates using an assumed allowable shear stress.",
            "Bearing reactions, keyways, stress concentration, fatigue and housing stiffness are not yet included.",
        ),
        cad_parameters={
            "gear_type": request.gear_type,
            "pressure_angle_deg": request.pressure_angle_deg,
            "module_mm": module_mm,
            "pinion_teeth": z1,
            "gear_teeth": z2,
            "face_width_mm": face_width,
            "center_distance_mm": center_distance,
            "input_shaft_diameter_mm": shafts.input_shaft_diameter_mm,
            "output_shaft_diameter_mm": shafts.output_shaft_diameter_mm,
        },
    )
    return replace(result, findings=tuple(run_preliminary_audit(request, result)))
