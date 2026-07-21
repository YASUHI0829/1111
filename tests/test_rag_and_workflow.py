from pathlib import Path

from gearbox_cad_agent import DesignRequest
from gearbox_cad_agent.agents.orchestrator import RunStage, RunState, run_engineering_workflow
from gearbox_cad_agent.rag import LocalKnowledgeIndex


def test_local_index_returns_traceable_evidence() -> None:
    index = LocalKnowledgeIndex.from_directory(Path("knowledge/public"))
    hits = index.search("bearing life and shaft fatigue", top_k=2)
    assert hits
    assert hits[0].evidence_id.startswith("local:")
    assert hits[0].locator.endswith(".md")


def test_workflow_generates_evidence_and_artifacts(tmp_path: Path) -> None:
    state = run_engineering_workflow(
        RunState(DesignRequest(power_kw=5.5, input_speed_rpm=960, target_ratio=3.2)),
        knowledge_dir=Path("knowledge/public"),
        output_dir=tmp_path,
    )
    assert state.stage == RunStage.COMPLETE
    assert state.error is None
    assert state.result is not None
    assert state.result.evidence
    assert state.artifacts is not None
    assert Path(state.artifacts["report"]).exists()


def test_workflow_captures_validation_failure() -> None:
    state = run_engineering_workflow(
        RunState(DesignRequest(power_kw=-1, input_speed_rpm=960, target_ratio=3.2))
    )
    assert state.stage == RunStage.FAILED
    assert "power_kw" in (state.error or "")
