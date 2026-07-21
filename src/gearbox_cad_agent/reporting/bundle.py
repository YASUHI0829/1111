from __future__ import annotations

import html
import json
import math
from collections.abc import Iterable
from pathlib import Path

from gearbox_cad_agent.calculations.involute import GearProfile, generate_gear_profile, rotate
from gearbox_cad_agent.domain.models import DesignRequest, DesignResult, Finding


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def _polygon_points(points: Iterable[tuple[float, float]], ox: float, oy: float, scale: float) -> str:
    return " ".join(f"{ox + x * scale:.2f},{oy - y * scale:.2f}" for x, y in points)


def _gear_svg(
    profile: GearProfile,
    cx: float,
    cy: float,
    scale: float,
    css_class: str,
    rotation_rad: float = 0.0,
) -> str:
    polygons = "".join(
        f'<polygon class="{css_class}" points="{_polygon_points(tuple(rotate(point, rotation_rad) for point in poly), cx, cy, scale)}" />'
        for poly in profile.tooth_polygons
    )
    root = profile.root_radius_mm * scale
    pitch = profile.pitch_radius_mm * scale
    base = profile.base_radius_mm * scale
    return (
        f'<circle class="gear-root" cx="{cx:.2f}" cy="{cy:.2f}" r="{root:.2f}" />'
        f"{polygons}"
        f'<circle class="pitch" cx="{cx:.2f}" cy="{cy:.2f}" r="{pitch:.2f}" />'
        f'<circle class="base" cx="{cx:.2f}" cy="{cy:.2f}" r="{base:.2f}" />'
        f'<circle class="hub" cx="{cx:.2f}" cy="{cy:.2f}" r="{max(5.0, root * 0.22):.2f}" />'
    )


def render_svg_preview(result: DesignResult, width: int = 1100, height: int = 620) -> str:
    g = result.geometry
    pinion = generate_gear_profile(g.module_mm, g.pinion_teeth, g.pressure_angle_deg, flank_points=8)
    gear = generate_gear_profile(g.module_mm, g.gear_teeth, g.pressure_angle_deg, flank_points=8)
    total_width_mm = g.pinion_outside_diameter_mm / 2 + g.center_distance_mm + g.gear_outside_diameter_mm / 2
    scale = min((width - 140) / total_width_mm, (height - 150) / g.gear_outside_diameter_mm)
    x1 = 70 + g.pinion_outside_diameter_mm / 2 * scale
    x2 = x1 + g.center_distance_mm * scale
    cy = height / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Generated involute gear pair preview">
<style>
svg {{ background: #071018; }}
.gear-a {{ fill:#183b4d; stroke:#52d7ff; stroke-width:1.15; }}
.gear-b {{ fill:#2d2349; stroke:#a78bfa; stroke-width:1.15; }}
.gear-root {{ fill:#0f202b; stroke:#294b5c; stroke-width:1; }}
.pitch {{ fill:none; stroke:#f5c451; stroke-dasharray:7 6; stroke-width:1; opacity:.8; }}
.base {{ fill:none; stroke:#7dd3fc; stroke-dasharray:2 5; stroke-width:.8; opacity:.45; }}
.hub {{ fill:#071018; stroke:#d7e5ed; stroke-width:1.3; }}
.dim {{ stroke:#64748b; stroke-width:1; }}
text {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; fill:#b7c7d1; font-size:15px; }}
.title {{ fill:#e6f4fa; font-size:20px; font-weight:700; }}
</style>
<text class="title" x="34" y="38">PARAMETRIC INVOLUTE GEAR MESH</text>
{_gear_svg(pinion, x1, cy, scale, 'gear-a')}
{_gear_svg(gear, x2, cy, scale, 'gear-b', math.pi / g.gear_teeth)}
<line class="dim" x1="{x1:.2f}" y1="{cy + gear.outside_radius_mm * scale + 40:.2f}" x2="{x2:.2f}" y2="{cy + gear.outside_radius_mm * scale + 40:.2f}" />
<text x="{(x1+x2)/2 - 80:.2f}" y="{cy + gear.outside_radius_mm * scale + 65:.2f}">a = {_fmt(g.center_distance_mm, 1)} mm</text>
<text x="34" y="{height-28}">m={_fmt(g.module_mm,1)} mm · z1/z2={g.pinion_teeth}/{g.gear_teeth} · i={_fmt(g.actual_ratio,4)} · α={_fmt(g.pressure_angle_deg,1)}°</text>
</svg>"""


def _finding_rows(findings: tuple[Finding, ...]) -> str:
    rows = []
    for finding in findings:
        rows.append(
            "<tr>"
            f'<td><span class="badge {html.escape(finding.severity)}">{html.escape(finding.severity)}</span></td>'
            f"<td>{html.escape(finding.rule_id)}</td>"
            f"<td>{html.escape(finding.message)}</td>"
            f"<td>{html.escape(finding.suggested_action or '—')}</td>"
            "</tr>"
        )
    return "".join(rows)


def render_html_report(request: DesignRequest, result: DesignResult) -> str:
    svg = render_svg_preview(result)
    g = result.geometry
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(request.project_name)} · Engineering Concept Report</title>
<style>
:root{{--bg:#071018;--panel:#0d1923;--panel2:#101f2b;--line:#233746;--text:#e6f4fa;--muted:#8ba1af;--cyan:#52d7ff;--violet:#a78bfa;--amber:#f5c451;}}
*{{box-sizing:border-box}} body{{margin:0;background:radial-gradient(circle at top right,#152940 0,#071018 45%);color:var(--text);font-family:Inter,ui-sans-serif,system-ui,sans-serif}}
.wrap{{max-width:1320px;margin:auto;padding:38px}} header{{display:flex;justify-content:space-between;gap:24px;align-items:flex-end;margin-bottom:26px}} h1{{margin:0;font-size:34px;letter-spacing:-.03em}} .eyebrow{{color:var(--cyan);font:700 12px ui-monospace;letter-spacing:.16em}} .status{{border:1px solid #644b12;background:#271f0d;color:#ffd66b;padding:10px 14px;border-radius:999px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(12,1fr);gap:18px}} .card{{background:linear-gradient(145deg,rgba(16,31,43,.96),rgba(10,20,29,.96));border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 20px 55px rgba(0,0,0,.25)}} .hero{{grid-column:span 8;padding:0;overflow:hidden}} .summary{{grid-column:span 4}} .wide{{grid-column:1/-1}} .half{{grid-column:span 6}} h2{{font-size:16px;margin:0 0 16px;color:#cfe7f2}} .kpis{{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}} .kpi{{border:1px solid var(--line);border-radius:13px;padding:14px;background:#09151e}} .kpi b{{display:block;font:700 23px ui-monospace;color:white}} .kpi span{{font-size:12px;color:var(--muted)}} table{{width:100%;border-collapse:collapse;font-size:13px}} th,td{{padding:11px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}} th{{color:var(--muted);font-weight:600}} .badge{{padding:4px 8px;border-radius:999px;font-size:11px;font-weight:800;text-transform:uppercase}} .critical{{background:#451a22;color:#ff8fa3}} .error{{background:#492411;color:#ffb37a}} .warning{{background:#493a0d;color:#ffd86d}} .info{{background:#12374a;color:#7fe1ff}} ul{{color:#b7c7d1;line-height:1.65}} code{{font-family:ui-monospace;color:#8fe7ff}} footer{{color:var(--muted);font-size:12px;padding:25px 4px}} @media(max-width:900px){{.hero,.summary,.half{{grid-column:1/-1}}.wrap{{padding:18px}}header{{display:block}}.status{{display:inline-block;margin-top:16px}}}}
</style></head><body><div class="wrap">
<header><div><div class="eyebrow">GEARBOX CAD AGENT · ENGINE v{result.engine_version}</div><h1>{html.escape(request.project_name)}</h1><div style="color:var(--muted);margin-top:8px">Auditable preliminary design bundle</div></div><div class="status">{html.escape(result.release_status)}</div></header>
<div class="grid"><section class="card hero">{svg}</section><section class="card summary"><h2>Design summary</h2><div class="kpis">
<div class="kpi"><span>Power</span><b>{_fmt(request.power_kw,1)} kW</b></div><div class="kpi"><span>Input speed</span><b>{_fmt(request.input_speed_rpm,0)} rpm</b></div>
<div class="kpi"><span>Actual ratio</span><b>{_fmt(g.actual_ratio,4)}</b></div><div class="kpi"><span>Module</span><b>{_fmt(g.module_mm,1)} mm</b></div>
<div class="kpi"><span>Center distance</span><b>{_fmt(g.center_distance_mm,1)} mm</b></div><div class="kpi"><span>Face width</span><b>{_fmt(g.face_width_mm,1)} mm</b></div>
<div class="kpi"><span>Pinion safety</span><b>{_fmt(result.strength.pinion_bending_safety,2)}</b></div><div class="kpi"><span>Pitch velocity</span><b>{_fmt(result.loads.pitch_line_velocity_m_s,2)} m/s</b></div>
</div></section>
<section class="card half"><h2>Kinematics and loads</h2><table><tbody>
<tr><th>Input torque</th><td>{_fmt(result.input_torque_nm)} N·m</td></tr><tr><th>Output torque</th><td>{_fmt(result.output_torque_nm)} N·m</td></tr><tr><th>Output speed</th><td>{_fmt(result.output_speed_rpm)} rpm</td></tr><tr><th>Tangential force</th><td>{_fmt(result.loads.tangential_force_n)} N</td></tr><tr><th>Radial force</th><td>{_fmt(result.loads.radial_force_n)} N</td></tr><tr><th>Dynamic factor</th><td>{_fmt(result.loads.dynamic_factor,3)}</td></tr></tbody></table></section>
<section class="card half"><h2>Mechanical screening</h2><table><tbody>
<tr><th>Pinion bending stress</th><td>{_fmt(result.strength.pinion_bending_stress_mpa)} MPa</td></tr><tr><th>Gear bending stress</th><td>{_fmt(result.strength.gear_bending_stress_mpa)} MPa</td></tr><tr><th>Input shaft estimate</th><td>{_fmt(result.shafts.input_shaft_diameter_mm,1)} mm</td></tr><tr><th>Output shaft estimate</th><td>{_fmt(result.shafts.output_shaft_diameter_mm,1)} mm</td></tr><tr><th>Input bearing C requirement</th><td>{_fmt(result.bearings.input_required_dynamic_capacity_n/1000)} kN</td></tr><tr><th>Housing envelope</th><td>{_fmt(result.housing.length_mm,0)} × {_fmt(result.housing.width_mm,0)} × {_fmt(result.housing.height_mm,0)} mm</td></tr></tbody></table></section>
<section class="card wide"><h2>Automated engineering findings</h2><table><thead><tr><th>Severity</th><th>Rule</th><th>Finding</th><th>Next action</th></tr></thead><tbody>{_finding_rows(result.findings)}</tbody></table></section>
<section class="card wide"><h2>Assumptions and release boundary</h2><ul>{''.join(f'<li>{html.escape(item)}</li>' for item in result.assumptions)}</ul></section></div>
<footer>Generated by Gearbox CAD Agent. Preliminary concept output only; critical findings block manufacturing release.</footer></div></body></html>"""


def render_design_bundle(request: DesignRequest, result: DesignResult, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    result_path = output_dir / "design_result.json"
    preview_path = output_dir / "gear_mesh_preview.svg"
    report_path = output_dir / "engineering_report.html"
    cad_path = output_dir / "cad_parameters.json"
    result_path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    preview_path.write_text(render_svg_preview(result), encoding="utf-8")
    report_path.write_text(render_html_report(request, result), encoding="utf-8")
    cad_path.write_text(json.dumps(result.cad_parameters, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"result": result_path, "preview": preview_path, "report": report_path, "cad": cad_path}
