from __future__ import annotations

from pathlib import Path


class CadQueryBackend:
    """Optional CadQuery implementation used from V0.2 onward."""

    def build(self, parameters: dict[str, float | int | str], output_dir: Path) -> list[Path]:
        try:
            import cadquery as cq
            from cadquery import exporters
        except ImportError as exc:
            raise RuntimeError("Install the 'cad' extra to use CadQueryBackend") from exc

        output_dir.mkdir(parents=True, exist_ok=True)
        module = float(parameters["module_mm"])
        z1 = int(parameters["pinion_teeth"])
        face_width = float(parameters["face_width_mm"])
        pitch_radius = module * z1 / 2.0

        # Deliberately a pitch-cylinder placeholder. A production gear must use
        # a verified involute tooth generator and tolerance strategy.
        pinion = cq.Workplane("XY").circle(pitch_radius).extrude(face_width)
        step_path = output_dir / "pinion_pitch_placeholder.step"
        stl_path = output_dir / "pinion_pitch_placeholder.stl"
        exporters.export(pinion, str(step_path))
        exporters.export(pinion, str(stl_path))
        return [step_path, stl_path]
