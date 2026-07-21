from __future__ import annotations

from pathlib import Path

from gearbox_cad_agent.calculations.involute import generate_gear_profile


class CadQueryBackend:
    """Generate real involute spur gears and a simplified gearbox assembly."""

    def build(self, parameters: dict[str, float | int | str], output_dir: Path) -> list[Path]:
        try:
            import cadquery as cq
            from cadquery import exporters
        except ImportError as exc:
            raise RuntimeError("Install the 'cad' extra to use CadQueryBackend") from exc

        output_dir.mkdir(parents=True, exist_ok=True)
        module = float(parameters["module_mm"])
        z1 = int(parameters["pinion_teeth"])
        z2 = int(parameters["gear_teeth"])
        face_width = float(parameters["face_width_mm"])
        center_distance = float(parameters["center_distance_mm"])
        alpha = float(parameters.get("pressure_angle_deg", 20.0))
        d_shaft_1 = float(parameters["input_shaft_diameter_mm"])
        d_shaft_2 = float(parameters["output_shaft_diameter_mm"])

        pinion = self._solid_gear(cq, module, z1, alpha, face_width, d_shaft_1)
        gear = (
            self._solid_gear(cq, module, z2, alpha, face_width, d_shaft_2)
            .rotate((0, 0, 0), (0, 0, 1), 180.0 / z2)
            .translate((center_distance, 0, 0))
        )
        shaft_length = face_width + 70.0
        shaft1 = (
            cq.Workplane("XY")
            .circle(d_shaft_1 / 2.0)
            .extrude(shaft_length)
            .translate((0, 0, -35.0))
        )
        shaft2 = (
            cq.Workplane("XY")
            .circle(d_shaft_2 / 2.0)
            .extrude(shaft_length)
            .translate((center_distance, 0, -35.0))
        )

        pinion_path = output_dir / "pinion.step"
        gear_path = output_dir / "gear.step"
        assembly_path = output_dir / "gearbox_concept.step"
        preview_stl = output_dir / "gear_pair.stl"
        exporters.export(pinion, str(pinion_path))
        exporters.export(gear, str(gear_path))
        exporters.export(pinion.union(gear).union(shaft1).union(shaft2), str(preview_stl))

        assembly = cq.Assembly(name="gearbox-concept")
        assembly.add(pinion, name="pinion")
        assembly.add(gear, name="gear")
        assembly.add(shaft1, name="input-shaft")
        assembly.add(shaft2, name="output-shaft")
        assembly.save(str(assembly_path))
        return [pinion_path, gear_path, assembly_path, preview_stl]

    @staticmethod
    def _solid_gear(cq, module: float, teeth: int, alpha: float, width: float, bore: float):
        profile = generate_gear_profile(module, teeth, alpha, flank_points=10)
        solid = cq.Workplane("XY").circle(profile.root_radius_mm).extrude(width)
        for polygon in profile.tooth_polygons:
            tooth = cq.Workplane("XY").polyline(list(polygon)).close().extrude(width)
            solid = solid.union(tooth)
        return solid.faces(">Z").workplane().hole(bore)
