from __future__ import annotations

import json
import sys
from pathlib import Path

from gearbox_cad_agent import DesignRequest, design_single_stage_gearbox


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("examples/design_request.json")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    request = DesignRequest(**payload)
    result = design_single_stage_gearbox(request)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
