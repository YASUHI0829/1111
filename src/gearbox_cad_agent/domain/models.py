from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

GearType = Literal["spur", "helical"]
Severity = Literal["info", "warning", "error", "critical"]


@dataclass(frozen=True, slots=True)
class MaterialSpec:
    name: str = "normalized medium-carbon steel"
    elastic_modulus_mpa: float = 206_000.0
    poisson_ratio: float = 0.30
    yield_strength_mpa: float = 420.0
    allowable_bending_mpa: float = 420.0
    allowable_shaft_stress_mpa: float = 85.0
    density_kg_m3: float = 7_850.0

    @classmethod
    def from_mapping(cls, value: MaterialSpec | Mapping[str, Any] | None) -> MaterialSpec:
        if value is None:
            return cls()
        if isinstance(value, cls):
            return value
        return cls(**dict(value))


@dataclass(frozen=True, slots=True)
class DesignRequest:
    power_kw: float
    input_speed_rpm: float
    target_ratio: float
    service_factor: float = 1.0
    efficiency: float = 0.96
    target_life_hours: float = 8_000.0
    gear_type: GearType = "spur"
    pressure_angle_deg: float = 20.0
    desired_bending_safety: float = 1.35
    shaft_bearing_span_mm: float = 160.0
    pinion_material: MaterialSpec = field(default_factory=MaterialSpec)
    gear_material: MaterialSpec = field(default_factory=MaterialSpec)
    max_center_distance_mm: float | None = None
    project_name: str = "Single-stage gearbox concept"

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> DesignRequest:
        data = dict(payload)
        data["pinion_material"] = MaterialSpec.from_mapping(data.get("pinion_material"))
        data["gear_material"] = MaterialSpec.from_mapping(data.get("gear_material"))
        return cls(**data)

    def validate(self) -> None:
        if self.power_kw <= 0:
            raise ValueError("power_kw must be positive")
        if self.input_speed_rpm <= 0:
            raise ValueError("input_speed_rpm must be positive")
        if not 1.1 <= self.target_ratio <= 8.0:
            raise ValueError("target_ratio must be between 1.1 and 8.0 for a single-stage MVP")
        if self.service_factor < 1.0:
            raise ValueError("service_factor must be >= 1.0")
        if not 0 < self.efficiency <= 1.0:
            raise ValueError("efficiency must be in (0, 1]")
        if self.target_life_hours <= 0:
            raise ValueError("target_life_hours must be positive")
        if self.gear_type not in ("spur", "helical"):
            raise ValueError("unsupported gear_type")
        if not 14.5 <= self.pressure_angle_deg <= 25.0:
            raise ValueError("pressure_angle_deg must be between 14.5 and 25 degrees")
        if self.desired_bending_safety < 1.0:
            raise ValueError("desired_bending_safety must be >= 1.0")
        if self.shaft_bearing_span_mm <= 0:
            raise ValueError("shaft_bearing_span_mm must be positive")
        if self.max_center_distance_mm is not None and self.max_center_distance_mm <= 0:
            raise ValueError("max_center_distance_mm must be positive when supplied")


@dataclass(frozen=True, slots=True)
class Evidence:
    evidence_id: str
    source_type: str
    title: str
    locator: str
    version: str | None = None
    excerpt: str | None = None
    license_note: str | None = None
    score: float | None = None


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    severity: Severity
    message: str
    field: str | None = None
    suggested_action: str | None = None
    evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class GearGeometry:
    module_mm: float
    pinion_teeth: int
    gear_teeth: int
    actual_ratio: float
    ratio_error_percent: float
    pressure_angle_deg: float
    circular_pitch_mm: float
    base_pitch_mm: float
    pinion_pitch_diameter_mm: float
    gear_pitch_diameter_mm: float
    pinion_base_diameter_mm: float
    gear_base_diameter_mm: float
    pinion_outside_diameter_mm: float
    gear_outside_diameter_mm: float
    pinion_root_diameter_mm: float
    gear_root_diameter_mm: float
    center_distance_mm: float
    face_width_mm: float


@dataclass(frozen=True, slots=True)
class GearLoads:
    tangential_force_n: float
    radial_force_n: float
    normal_force_n: float
    pitch_line_velocity_m_s: float
    dynamic_factor: float


@dataclass(frozen=True, slots=True)
class StrengthScreening:
    method: str
    pinion_lewis_factor: float
    gear_lewis_factor: float
    pinion_bending_stress_mpa: float
    gear_bending_stress_mpa: float
    pinion_bending_safety: float
    gear_bending_safety: float
    required_bending_safety: float


@dataclass(frozen=True, slots=True)
class ShaftEstimate:
    input_shaft_diameter_mm: float
    output_shaft_diameter_mm: float
    input_bending_moment_nmm: float
    output_bending_moment_nmm: float
    assumed_allowable_stress_mpa: float


@dataclass(frozen=True, slots=True)
class BearingScreening:
    input_bearing_reaction_n: float
    output_bearing_reaction_n: float
    input_required_dynamic_capacity_n: float
    output_required_dynamic_capacity_n: float
    target_life_million_revolutions_input: float
    target_life_million_revolutions_output: float


@dataclass(frozen=True, slots=True)
class HousingEnvelope:
    length_mm: float
    width_mm: float
    height_mm: float
    estimated_internal_clearance_mm: float


@dataclass(frozen=True, slots=True)
class DesignResult:
    output_speed_rpm: float
    input_torque_nm: float
    output_torque_nm: float
    geometry: GearGeometry
    loads: GearLoads
    strength: StrengthScreening
    shafts: ShaftEstimate
    bearings: BearingScreening
    housing: HousingEnvelope
    assumptions: tuple[str, ...] = ()
    findings: tuple[Finding, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    cad_parameters: dict[str, Any] = field(default_factory=dict)
    engine_version: str = "0.2.0"
    release_status: str = "blocked-preliminary"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
