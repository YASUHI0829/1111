from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

GearType = Literal["spur", "helical"]
Severity = Literal["info", "warning", "error", "critical"]


@dataclass(frozen=True, slots=True)
class DesignRequest:
    power_kw: float
    input_speed_rpm: float
    target_ratio: float
    service_factor: float = 1.0
    efficiency: float = 0.96
    target_life_hours: float = 8000.0
    gear_type: GearType = "spur"
    pressure_angle_deg: float = 20.0

    def validate(self) -> None:
        if self.power_kw <= 0:
            raise ValueError("power_kw must be positive")
        if self.input_speed_rpm <= 0:
            raise ValueError("input_speed_rpm must be positive")
        if not 1.1 <= self.target_ratio <= 8.0:
            raise ValueError("target_ratio must be between 1.1 and 8.0 for the MVP")
        if self.service_factor < 1.0:
            raise ValueError("service_factor must be >= 1.0")
        if not 0 < self.efficiency <= 1.0:
            raise ValueError("efficiency must be in (0, 1]")
        if self.target_life_hours <= 0:
            raise ValueError("target_life_hours must be positive")
        if self.gear_type not in ("spur", "helical"):
            raise ValueError("unsupported gear_type")


@dataclass(frozen=True, slots=True)
class Evidence:
    evidence_id: str
    source_type: str
    title: str
    locator: str
    version: str | None = None
    excerpt: str | None = None
    license_note: str | None = None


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
    pinion_pitch_diameter_mm: float
    gear_pitch_diameter_mm: float
    center_distance_mm: float
    face_width_mm: float


@dataclass(frozen=True, slots=True)
class ShaftEstimate:
    input_shaft_diameter_mm: float
    output_shaft_diameter_mm: float
    assumed_allowable_shear_mpa: float


@dataclass(frozen=True, slots=True)
class DesignResult:
    output_speed_rpm: float
    input_torque_nm: float
    output_torque_nm: float
    geometry: GearGeometry
    shafts: ShaftEstimate
    assumptions: tuple[str, ...] = ()
    findings: tuple[Finding, ...] = ()
    evidence: tuple[Evidence, ...] = ()
    cad_parameters: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
