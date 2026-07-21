# Deployment

## Static workbench

The `web/` workbench has no runtime dependency and can be hosted on Vercel, GitHub Pages, nginx or any static host. `vercel.json` is included to replace the obsolete deployment configuration from the repository's former project.

## API service

Install `.[api]` and run:

```bash
uvicorn gearbox_cad_agent.api.app:app --host 0.0.0.0 --port 8000
```

For production, place CAD generation in an isolated worker container with CPU, memory and wall-time limits. Do not execute arbitrary model-generated Python in the API process.

## CAD worker

Install `.[cad]` in a dedicated image with the OCCT/CadQuery runtime. Persist generated STEP/STL files in object storage and retain content hashes in the design run record.

## Production data services

- PostgreSQL: projects, design versions, runs, findings, approvals and artifact metadata;
- Qdrant: governed knowledge chunks and hybrid retrieval metadata;
- object storage: licensed sources, reports and CAD artifacts;
- OpenTelemetry collector: tool, retrieval and workflow traces.
