import json
from pathlib import Path

from gearbox_cad_agent import DesignRequest, design_single_stage_gearbox
from gearbox_cad_agent.reporting import render_design_bundle, render_svg_preview


def test_svg_contains_real_profile_elements() -> None:
    result = design_single_stage_gearbox(
        DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2)
    )
    svg = render_svg_preview(result)
    assert svg.startswith("<svg")
    assert svg.count("<polygon") == result.geometry.pinion_teeth + result.geometry.gear_teeth
    assert "PARAMETRIC INVOLUTE GEAR MESH" in svg


def test_design_bundle_is_reproducible(tmp_path: Path) -> None:
    request = DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2)
    result = design_single_stage_gearbox(request)
    paths = render_design_bundle(request, result, tmp_path)
    assert set(paths) == {"result", "preview", "report", "cad"}
    assert all(path.exists() for path in paths.values())
    payload = json.loads(paths["result"].read_text(encoding="utf-8"))
    assert payload["geometry"]["pinion_teeth"] == 20
    assert "critical" in paths["report"].read_text(encoding="utf-8")
