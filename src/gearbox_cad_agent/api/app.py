from __future__ import annotations

from pathlib import Path

from gearbox_cad_agent.agents.orchestrator import RunState, run_engineering_workflow
from gearbox_cad_agent.domain.models import DesignRequest


def create_app():
    try:
        from fastapi import FastAPI, HTTPException
        from fastapi.middleware.cors import CORSMiddleware
    except ImportError as exc:
        raise RuntimeError("Install the 'api' extra to run the FastAPI service") from exc

    app = FastAPI(title="Gearbox CAD Agent API", version="0.2.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "engine": "0.2.0"}

    @app.post("/api/v1/designs/preview")
    def preview(payload: dict) -> dict:
        state = run_engineering_workflow(
            RunState(request=DesignRequest.from_dict(payload)),
            knowledge_dir=Path("knowledge/public"),
        )
        if state.error or state.result is None:
            raise HTTPException(status_code=422, detail=state.error or "unknown design error")
        return state.result.to_dict()

    return app


app = create_app()
