from __future__ import annotations

import math
from dataclasses import replace

from gearbox_cad_agent.audit.rules import run_preliminary_audit
from gearbox_cad_agent.domain.models import (
    BearingScreening,
    DesignRequest,
    DesignResult,
    GearGeometry,
    GearLoads,
    HousingEnvelope,
    ShaftEstimate,
    StrengthScreening,
)

STANDARD_MODULES_MM = (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)


def _select_tooth_pair(target_ratio: float, min_pinion_teeth: int = 18) -> tuple[int, int]:
    best: tuple[float, int, int] | None = None
    for z1 in range(min_pinion_teeth, 49):
        for z2 in {math.floor(target_ratio * z1), round(target_ratio * z1), math.ceil(target_ratio * z1)}:
            if not 20 <= z2 <= 220:
                continue
            actual = z2 / z1
            ratio_error = abs(actual - target_ratio) / target_ratio
            compactness_penalty = 0.00015 * (z1 + z2)
            hunting_penalty = 0.002 if math.gcd(z1, z2) > 1 else 0.0
            score = ratio_error + compactness_penalty + hunting_penalty
            candidate = (score, z1, z2)
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise ValueError("no feasible tooth pair found")
    return best[1], best[2]


def _lewis_factor(teeth: int, pressure_angle_deg: float) -> float:
    if abs(pressure_angle_deg - 20.0) <= 1.0:
        return max(0.04, 0.154 - 0.912 / teeth)
    correction = math.cos(math.radians(20.0)) / math.cos(math.radians(pressure_angle_deg))
    return max(0.035, (0.154 - 0.912 / teeth) / correction)


def _dynamic_factor(pitch_line_velocity_m_s: float) -> float:
    return 1.0 + max(0.0, pitch_line_velocity_m_s) / 12.0


def _bending_stress_mpa(
    torque_nm: float,
    module_mm: float,
    teeth: int,
    face_width_mm: float,
    lewis_factor: float,
    dynamic_factor: float,
) -> float:
    pitch_diameter_mm = module_mm * teeth
    tangential_force_n = 2.0 * torque_nm * 1_000.0 / pitch_diameter_mm
    return tangential_force_n * dynamic_factor / (face_width_mm * module_mm * lewis_factor)


def _select_module(
    request: DesignRequest,
    torque_nm: float,
    pinion_teeth: int,
    gear_teeth: int,
) -> tuple[float, float, float, float, float, float]:
    pinion_y = _lewis_factor(pinion_teeth, request.pressure_angle_deg)
    gear_y = _lewis_factor(gear_teeth, request.pressure_angle_deg)
    for module_mm in STANDARD_MODULES_MM:
        pitch_diameter_mm = module_mm * pinion_teeth
        velocity = math.pi * (pitch_diameter_mm / 1_000.0) * request.input_speed_rpm / 60.0
        kv = _dynamic_factor(velocity)
        face_width_mm = max(8.0 * module_mm, min(12.0 * module_mm, 10.0 * module_mm))
        pinion_stress = _bending_stress_mpa(
            torque_nm, module_mm, pinion_teeth, face_width_mm, pinion_y, kv
        )
        gear_stress = _bending_stress_mpa(
            torque_nm, module_mm, pinion_teeth, face_width_mm, gear_y, kv
        )
        pinion_safety = request.pinion_material.allowable_bending_mpa / pinion_stress
        gear_safety = request.gear_material.allowable_bending_mpa / gear_stress
        center_distance = module_mm * (pinion_teeth + gear_teeth) / 2.0
        if request.max_center_distance_mm is not None and center_distance > request.max_center_distance_mm:
            continue
        if min(pinion_safety, gear_safety) >= request.desired_bending_safety:
            return module_mm, face_width_mm, kv, pinion_stress, gear_stress, velocity
    raise ValueError("no standard module satisfies the current screening constraints")


def _combined_shaft_diameter(
    torque_nm: float,
    radial_load_n: float,
    span_mm: float,
    allowable_stress_mpa: float,
) -> tuple[float, float]:
    bending_moment_nmm = radial_load_n * span_mm / 4.0
    torque_nmm = torque_nm * 1_000.0
    equivalent_moment = math.sqrt(bending_moment_nmm**2 + 0.75 * torque_nmm**2)
    diameter = (32.0 * equivalent_moment / (math.pi * allowable_stress_mpa)) ** (1.0 / 3.0)
    return math.ceil(diameter / 2.0) * 2.0, bending_moment_nmm


def _bearing_capacity(reaction_n: float, speed_rpm: float, life_hours: float) -> tuple[float, float]:
    life_million_rev = 60.0 * speed_rpm * life_hours / 1_000_000.0
    required_capacity = reaction_n * max(life_million_rev, 1e-9) ** (1.0 / 3.0)
    return required_capacity, life_million_rev


def design_single_stage_gearbox(request: DesignRequest) -> DesignResult:
    request.validate()
    if request.gear_type != "spur":
        raise NotImplementedError("helical gear calculations require a verified axial-load model")

    design_power_kw = request.power_kw * request.service_factor
    input_torque_nm = 9_550.0 * design_power_kw / request.input_speed_rpm
    output_speed_rpm = request.input_speed_rpm / request.target_ratio
    output_torque_nm = input_torque_nm * request.target_ratio * request.efficiency

    z1, z2 = _select_tooth_pair(request.target_ratio)
    actual_ratio = z2 / z1
    module_mm, face_width_mm, kv, pinion_stress, gear_stress, velocity = _select_module(
        request, input_torque_nm, z1, z2
    )

    alpha = math.radians(request.pressure_angle_deg)
    d1 = module_mm * z1
    d2 = module_mm * z2
    center_distance = (d1 + d2) / 2.0
    tangential_force_n = 2.0 * input_torque_nm * 1_000.0 / d1
    radial_force_n = tangential_force_n * math.tan(alpha)
    normal_force_n = tangential_force_n / math.cos(alpha)

    pinion_y = _lewis_factor(z1, request.pressure_angle_deg)
    gear_y = _lewis_factor(z2, request.pressure_angle_deg)
    pinion_safety = request.pinion_material.allowable_bending_mpa / pinion_stress
    gear_safety = request.gear_material.allowable_bending_mpa / gear_stress

    resultant_load = math.hypot(tangential_force_n, radial_force_n)
    input_diameter, input_moment = _combined_shaft_diameter(
        input_torque_nm,
        resultant_load,
        request.shaft_bearing_span_mm,
        request.pinion_material.allowable_shaft_stress_mpa,
    )
    output_diameter, output_moment = _combined_shaft_diameter(
        output_torque_nm,
        resultant_load,
        request.shaft_bearing_span_mm,
        request.gear_material.allowable_shaft_stress_mpa,
    )

    reaction_n = resultant_load / 2.0
    input_capacity, input_life_mrev = _bearing_capacity(
        reaction_n, request.input_speed_rpm, request.target_life_hours
    )
    output_capacity, output_life_mrev = _bearing_capacity(
        reaction_n, output_speed_rpm, request.target_life_hours
    )

    geometry = GearGeometry(
        module_mm=module_mm,
        pinion_teeth=z1,
        gear_teeth=z2,
        actual_ratio=actual_ratio,
        ratio_error_percent=100.0 * abs(actual_ratio - request.target_ratio) / request.target_ratio,
        pressure_angle_deg=request.pressure_angle_deg,
        circular_pitch_mm=math.pi * module_mm,
        base_pitch_mm=math.pi * module_mm * math.cos(alpha),
        pinion_pitch_diameter_mm=d1,
        gear_pitch_diameter_mm=d2,
        pinion_base_diameter_mm=d1 * math.cos(alpha),
        gear_base_diameter_mm=d2 * math.cos(alpha),
        pinion_outside_diameter_mm=d1 + 2.0 * module_mm,
        gear_outside_diameter_mm=d2 + 2.0 * module_mm,
        pinion_root_diameter_mm=max(module_mm, d1 - 2.5 * module_mm),
        gear_root_diameter_mm=max(module_mm, d2 - 2.5 * module_mm),
        center_distance_mm=center_distance,
        face_width_mm=face_width_mm,
    )
    loads = GearLoads(
        tangential_force_n=tangential_force_n,
        radial_force_n=radial_force_n,
        normal_force_n=normal_force_n,
        pitch_line_velocity_m_s=velocity,
        dynamic_factor=kv,
    )
    strength = StrengthScreening(
        method="Lewis bending screening with transparent velocity factor",
        pinion_lewis_factor=pinion_y,
        gear_lewis_factor=gear_y,
        pinion_bending_stress_mpa=pinion_stress,
        gear_bending_stress_mpa=gear_stress,
        pinion_bending_safety=pinion_safety,
        gear_bending_safety=gear_safety,
        required_bending_safety=request.desired_bending_safety,
    )
    shafts = ShaftEstimate(
        input_shaft_diameter_mm=input_diameter,
        output_shaft_diameter_mm=output_diameter,
        input_bending_moment_nmm=input_moment,
        output_bending_moment_nmm=output_moment,
        assumed_allowable_stress_mpa=min(
            request.pinion_material.allowable_shaft_stress_mpa,
            request.gear_material.allowable_shaft_stress_mpa,
        ),
    )
    bearings = BearingScreening(
        input_bearing_reaction_n=reaction_n,
        output_bearing_reaction_n=reaction_n,
        input_required_dynamic_capacity_n=input_capacity,
        output_required_dynamic_capacity_n=output_capacity,
        target_life_million_revolutions_input=input_life_mrev,
        target_life_million_revolutions_output=output_life_mrev,
    )
    clearance = max(12.0, 4.0 * module_mm)
    housing = HousingEnvelope(
        length_mm=(
            center_distance
            + geometry.pinion_outside_diameter_mm / 2.0
            + geometry.gear_outside_diameter_mm / 2.0
            + 2.0 * clearance
        ),
        width_mm=face_width_mm + 2.0 * clearance,
        height_mm=geometry.gear_outside_diameter_mm + 2.0 * clearance,
        estimated_internal_clearance_mm=clearance,
    )

    result = DesignResult(
        output_speed_rpm=output_speed_rpm,
        input_torque_nm=input_torque_nm,
        output_torque_nm=output_torque_nm,
        geometry=geometry,
        loads=loads,
        strength=strength,
        shafts=shafts,
        bearings=bearings,
        housing=housing,
        assumptions=(
            "Lewis bending is used only as a transparent screening calculation.",
            "Formal ISO 6336/JIS/AGMA pitting, root stress and life factors are not yet implemented.",
            "Shafts are screened as simply supported beams with the gear centered between bearings.",
            "Bearing capacity is an L10 ball-bearing screening value; catalog selection is still required.",
            "Housing dimensions are a packaging envelope, not a casting or stiffness design.",
        ),
        cad_parameters={
            "gear_type": request.gear_type,
            "pressure_angle_deg": request.pressure_angle_deg,
            "module_mm": module_mm,
            "pinion_teeth": z1,
            "gear_teeth": z2,
            "face_width_mm": face_width_mm,
            "center_distance_mm": center_distance,
            "input_shaft_diameter_mm": input_diameter,
            "output_shaft_diameter_mm": output_diameter,
            "housing_length_mm": housing.length_mm,
            "housing_width_mm": housing.width_mm,
            "housing_height_mm": housing.height_mm,
        },
    )
    return replace(result, findings=tuple(run_preliminary_audit(request, result)))
