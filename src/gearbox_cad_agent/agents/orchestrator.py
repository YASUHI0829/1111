from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from gearbox_cad_agent.calculations.gearbox import design_single_stage_gearbox
from gearbox_cad_agent.domain.models import DesignRequest, DesignResult


class RunStage(StrEnum):
    NORMALIZE = "normalize"
    RETRIEVE = "retrieve"
    CALCULATE = "calculate"
    CAD = "cad"
    AUDIT = "audit"
    HUMAN_REVIEW = "human_review"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(slots=True)
class RunState:
    request: DesignRequest
    stage: RunStage = RunStage.NORMALIZE
    evidence: list[dict[str, Any]] | None = None
    result: DesignResult | None = None
    error: str | None = None


def run_mvp(state: RunState) -> RunState:
    """Deterministic orchestration skeleton.

    LangGraph should replace this function when persistence, retries and human
    approval nodes are added. The domain tools must remain deterministic.
    """
    try:
        state.request.validate()
        state.stage = RunStage.RETRIEVE
        state.evidence = []  # RAG integration point
        state.stage = RunStage.CALCULATE
        state.result = design_single_stage_gearbox(state.request)
        state.stage = RunStage.AUDIT
        state.stage = RunStage.HUMAN_REVIEW
        state.stage = RunStage.COMPLETE
        return state
    except Exception as exc:  # boundary for workflow error capture
        state.stage = RunStage.FAILED
        state.error = str(exc)
        return state
