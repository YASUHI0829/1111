from __future__ import annotations

from gearbox_cad_agent.domain.models import DesignRequest, DesignResult, Finding


def run_preliminary_audit(request: DesignRequest, result: DesignResult) -> list[Finding]:
    findings: list[Finding] = []

    if result.geometry.ratio_error_percent > 1.0:
        findings.append(
            Finding(
                rule_id="GBX-RATIO-001",
                severity="warning",
                field="actual_ratio",
                message=f"Actual ratio differs from target by {result.geometry.ratio_error_percent:.2f}%.",
                suggested_action="Search a wider tooth-count range or move to a multi-stage architecture.",
            )
        )

    if result.geometry.pinion_teeth < 18:
        findings.append(
            Finding(
                rule_id="GBX-GEAR-UNDERCUT-001",
                severity="error",
                field="pinion_teeth",
                message="Pinion tooth count is below the current undercut guardrail.",
                suggested_action="Increase tooth count or implement a verified profile-shift design.",
            )
        )

    minimum_safety = min(
        result.strength.pinion_bending_safety, result.strength.gear_bending_safety
    )
    if minimum_safety < request.desired_bending_safety:
        findings.append(
            Finding(
                rule_id="GBX-BENDING-SCREEN-001",
                severity="error",
                field="module_mm",
                message=(
                    f"Screening bending safety {minimum_safety:.2f} is below the requested "
                    f"{request.desired_bending_safety:.2f}."
                ),
                suggested_action="Increase module or face width, or select a stronger material.",
            )
        )

    if result.loads.pitch_line_velocity_m_s > 20.0:
        findings.append(
            Finding(
                rule_id="GBX-VELOCITY-001",
                severity="warning",
                message="Pitch-line velocity is outside the intended low/medium-speed MVP range.",
                suggested_action="Use a verified dynamic factor, quality grade, lubrication and thermal model.",
            )
        )

    if result.geometry.ratio_error_percent <= 0.1:
        findings.append(
            Finding(
                rule_id="GBX-RATIO-INFO-001",
                severity="info",
                message="The selected tooth pair closely matches the requested transmission ratio.",
            )
        )

    findings.append(
        Finding(
            rule_id="GBX-FORMAL-STANDARD-001",
            severity="critical",
            message=(
                "Formal standard-compliant root, pitting, scuffing, shaft fatigue, bearing catalog, "
                "fit/tolerance and housing checks remain required before manufacturing release."
            ),
            suggested_action="Complete the M1 engineering verification pack and independent review.",
        )
    )
    return findings
