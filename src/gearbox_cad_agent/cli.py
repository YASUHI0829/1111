from __future__ import annotations

import argparse
import json
from pathlib import Path

from gearbox_cad_agent.agents.orchestrator import RunState, run_engineering_workflow
from gearbox_cad_agent.domain.models import DesignRequest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gearbox-cad-agent")
    subparsers = parser.add_subparsers(dest="command", required=True)
    design = subparsers.add_parser("design", help="run the preliminary engineering workflow")
    design.add_argument("--input", type=Path, default=Path("examples/design_request.json"))
    design.add_argument("--output", type=Path, default=Path("artifacts/demo"))
    design.add_argument("--knowledge", type=Path, default=Path("knowledge/public"))
    return parser


def main() -> None:
    args = _parser().parse_args()
    if args.command == "design":
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        state = run_engineering_workflow(
            RunState(request=DesignRequest.from_dict(payload)),
            knowledge_dir=args.knowledge,
            output_dir=args.output,
        )
        if state.error:
            raise SystemExit(state.error)
        assert state.result is not None
        print(json.dumps({"stage": state.stage, "artifacts": state.artifacts, "result": state.result.to_dict()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
