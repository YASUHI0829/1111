# Gearbox CAD Agent

A standard-grounded, auditable **RAG + Agent + parametric CAD** platform for mechanical design automation, starting from a single-stage cylindrical gearbox.

## Product idea

The system does not ask an LLM to invent engineering answers or geometry. It uses the LLM only to interpret requirements, retrieve evidence, plan deterministic tool calls, explain results and propose bounded changes.

```text
requirements
  -> standards / rule retrieval
  -> deterministic calculations
  -> parametric CAD
  -> drawing generation
  -> engineering and geometry audit
  -> bounded repair
  -> human approval
```

## Current MVP

Implemented now:

- structured gearbox design request;
- preliminary ratio, torque, module and shaft estimates;
- deterministic audit findings and release gates;
- CadQuery backend interface and pitch-cylinder placeholder;
- Agent orchestration skeleton;
- product, architecture, OSS landscape and roadmap documents;
- tests and GitHub Actions CI.

The current module and shaft sizing are explicitly preliminary. Formal bending/contact strength, bearing life, fatigue, key, housing and drawing checks remain blocking milestones before manufacturing use.

## Example

```bash
python -m pip install -e .[dev]
python scripts/run_mvp_demo.py examples/design_request.json
pytest -q
```

Example request:

```json
{
  "power_kw": 5.5,
  "input_speed_rpm": 960,
  "target_ratio": 3.2,
  "service_factor": 1.2,
  "efficiency": 0.96,
  "target_life_hours": 12000,
  "gear_type": "spur",
  "pressure_angle_deg": 20
}
```

Expected preliminary result:

- teeth: 20 / 64;
- actual ratio: 3.2;
- module: 3 mm;
- center distance: 126 mm;
- input/output shaft estimates: about 24 / 34 mm.

## Target architecture

- **Orchestration:** LangGraph with persistence and human approval nodes
- **RAG:** LlamaIndex or Haystack + Qdrant + multilingual reranker
- **Engineering core:** versioned Python calculators with golden cases
- **CAD:** CadQuery first, OCCT/pythonOCC for geometry authority
- **Drawings:** FreeCAD TechDraw
- **Backend:** FastAPI + PostgreSQL + object storage
- **Frontend:** Next.js + three.js, CAD-style workbench
- **Tool protocol:** backend-neutral tool registry, MCP-compatible adapters where useful

## Repository layout

```text
src/gearbox_cad_agent/  domain, calculations, audit, RAG, agents and CAD
knowledge/              governed rule and evidence packs
schemas/                external JSON contracts
docs/                   architecture, PRD, landscape and roadmap
examples/                reproducible design requests
scripts/                 CLI demo
tests/                   deterministic tests
frontend/                UI implementation notes
```

## Engineering principles

1. Deterministic core, probabilistic orchestration.
2. Every engineering recommendation must carry source/version provenance.
3. Units are explicit and validated.
4. CAD output is regenerated from parameters, never edited as an opaque binary.
5. Critical findings stop release.
6. Model-generated code runs only in a restricted, reviewed tool boundary.
7. Licensed standards are referenced through metadata and private storage, not copied into the public repository.

## Roadmap

1. standard-compliant gear and shaft calculations;
2. governed hybrid RAG with evaluation set;
3. involute gears, shafts, bearings and housing in CadQuery;
4. STEP/STL export, geometry validation and interference checks;
5. TechDraw drawings and drawing-rule audit;
6. bounded repair loop and human approval;
7. plugin platform for other mechanical products and commercial CAD adapters.

See `docs/roadmap.md` for details.

## License

MIT for repository code. External standards, handbooks, models and supplier catalogs retain their own licenses.
