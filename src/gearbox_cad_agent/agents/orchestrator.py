from __future__ import annotations

from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path

from gearbox_cad_agent.calculations.gearbox import design_single_stage_gearbox
from gearbox_cad_agent.domain.models import DesignRequest, DesignResult, Evidence
from gearbox_cad_agent.rag.local_index import LocalKnowledgeIndex
from gearbox_cad_agent.reporting.bundle import render_design_bundle


class RunStage(StrEnum):
    NORMALIZE = "normalize"
    RETRIEVE = "retrieve"
    CALCULATE = "calculate"
    REPORT = "report"
    HUMAN_REVIEW = "human_review"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(slots=True)
class RunState:
    request: DesignRequest
    stage: RunStage = RunStage.NORMALIZE
    evidence: tuple[Evidence, ...] = ()
    result: DesignResult | None = None
    artifacts: dict[str, str] | None = None
    error: str | None = None


def run_engineering_workflow(
    state: RunState,
    *,
    knowledge_dir: Path | None = None,
    output_dir: Path | None = None,
) -> RunState:
    """Run the dependency-free engineering workflow.

    The state contract is deliberately compatible with later LangGraph persistence.
    """
    try:
        state.request.validate()
        state.stage = RunStage.RETRIEVE
        if knowledge_dir is not None and knowledge_dir.exists():
            index = LocalKnowledgeIndex.from_directory(knowledge_dir)
            state.evidence = index.search(
                "gear tooth bending shaft bearing life agent release involute geometry", top_k=4
            )
        state.stage = RunStage.CALCULATE
        result = design_single_stage_gearbox(state.request)
        state.result = replace(result, evidence=state.evidence)
        if output_dir is not None:
            state.stage = RunStage.REPORT
            paths = render_design_bundle(state.request, state.result, output_dir)
            state.artifacts = {name: str(path) for name, path in paths.items()}
        state.stage = RunStage.HUMAN_REVIEW
        state.stage = RunStage.COMPLETE
        return state
    except Exception as exc:
        state.stage = RunStage.FAILED
        state.error = f"{type(exc).__name__}: {exc}"
        return state


# Backward-compatible name.
run_mvp = run_engineering_workflow
