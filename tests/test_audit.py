from gearbox_cad_agent import DesignRequest, design_single_stage_gearbox


def test_formal_standard_check_is_a_release_gate() -> None:
    result = design_single_stage_gearbox(
        DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2, service_factor=1.2)
    )
    assert any(
        finding.rule_id == "GBX-FORMAL-STANDARD-001" and finding.severity == "critical"
        for finding in result.findings
    )
    assert result.release_status == "blocked-preliminary"


def test_close_ratio_creates_information_finding() -> None:
    result = design_single_stage_gearbox(
        DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2)
    )
    assert any(finding.rule_id == "GBX-RATIO-INFO-001" for finding in result.findings)
