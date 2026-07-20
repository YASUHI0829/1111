from gearbox_cad_agent import DesignRequest, design_single_stage_gearbox


def test_missing_strength_check_is_a_release_gate() -> None:
    result = design_single_stage_gearbox(
        DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2, service_factor=1.2)
    )
    assert any(f.rule_id == "GBX-STRENGTH-001" and f.severity == "critical" for f in result.findings)
