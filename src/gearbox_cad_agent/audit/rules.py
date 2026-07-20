from __future__ import annotations

from gearbox_cad_agent.domain.models import DesignRequest, DesignResult, Finding


def run_preliminary_audit(request: DesignRequest, result: DesignResult) -> list[Finding]:
    findings: list[Finding] = []

    ratio_error = abs(result.geometry.actual_ratio - request.target_ratio) / request.target_ratio
    if ratio_error > 0.02:
        findings.append(
            Finding(
                rule_id="GBX-RATIO-001",
                severity="warning",
                field="actual_ratio",
                message=f"Actual ratio differs from target by {ratio_error:.2%}.",
                suggested_action="Search a wider tooth-count range or allow profile shift/multi-stage design.",
            )
        )

    if result.geometry.pinion_teeth < 18:
        findings.append(
            Finding(
                rule_id="GBX-GEAR-UNDERCUT-001",
                severity="error",
                field="pinion_teeth",
                message="Pinion tooth count is below the MVP undercut guardrail.",
                suggested_action="Increase pinion teeth or apply a verified profile-shift design.",
            )
        )

    if request.gear_type == "helical":
        findings.append(
            Finding(
                rule_id="GBX-HELICAL-001",
                severity="warning",
                message="Helical gear axial force and normal-module conversion are not implemented in V0.1.",
                suggested_action="Use spur gears for the current MVP or implement the helical calculation pack.",
            )
        )

    findings.append(
        Finding(
            rule_id="GBX-STRENGTH-001",
            severity="critical",
            message="Formal tooth-root bending and contact stress checks are not implemented yet.",
            suggested_action="Complete a standard-compliant strength calculation before manufacturing use.",
        )
    )
    return findings
