"""Standard-grounded gearbox design and CAD automation core."""

from .calculations.gearbox import design_single_stage_gearbox
from .domain.models import DesignRequest, DesignResult, MaterialSpec

__all__ = ["DesignRequest", "DesignResult", "MaterialSpec", "design_single_stage_gearbox"]
__version__ = "0.2.0"
