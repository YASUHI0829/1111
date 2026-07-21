# Frontend

The deployable zero-dependency engineering workbench currently lives in `web/`.
It implements a CAD-style layout, interactive deterministic concept calculation,
analytic involute SVG generation, engineering findings, Agent trace and JSON export.

The production migration path is Next.js + TypeScript + three.js, consuming the
FastAPI endpoint under `/api/v1/designs/preview`. The static workbench remains a
useful offline demonstrator and visual regression target.
