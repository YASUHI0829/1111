"""Gearbox CAD Agent package."""

from .calculations.gearbox import design_single_stage_gearbox
from .domain.models import DesignRequest, DesignResult

__all__ = ["DesignRequest", "DesignResult", "design_single_stage_gearbox"]
