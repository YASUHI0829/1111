from __future__ import annotations

from pathlib import Path
from typing import Protocol


class CadBackend(Protocol):
    def build(self, parameters: dict[str, float | int | str], output_dir: Path) -> list[Path]:
        """Build CAD artifacts and return generated file paths."""
