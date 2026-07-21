# Gearbox CAD Agent

> **Auditable RAG + Agent + deterministic engineering + parametric CAD**, beginning with a single-stage spur gearbox.

The project is designed as an engineering product rather than a chat demo. An LLM may interpret requirements, retrieve evidence, choose tools and explain results, but numerical design, unit conversion, release gates and geometry are implemented as versioned deterministic code.

## What V0.2 can do now

- accept power, speed, ratio, duty, life, material and packaging constraints;
- select a compact tooth pair and a standard module;
- calculate torque, pitch-line velocity, tangential/radial/normal gear loads;
- run transparent Lewis tooth-root bending screening and safety-factor selection;
- estimate combined bending/torsion shaft diameters;
- estimate ball-bearing L10 dynamic-capacity requirements;
- produce a preliminary housing packaging envelope;
- generate analytic involute tooth profiles for both gears;
- export a reproducible design bundle containing JSON, CAD parameters, SVG and a polished HTML engineering report;
- retrieve traceable evidence from a dependency-free local knowledge index;
- run an explicit Agent-style workflow with validation, retrieval, calculation, reporting and release review;
- expose an optional FastAPI endpoint;
- generate STEP/STL through the optional CadQuery backend;
- provide a deployable CAD-style web workbench with live gear generation, engineering checks, Agent trace and JSON export.

![Architecture](https://img.shields.io/badge/core-deterministic-4dd9ff)
![Tests](https://img.shields.io/badge/tests-26%20passing-55e6ac)
![Release](https://img.shields.io/badge/manufacturing-blocked%20until%20formal%20verification-f5c451)

## Product loop

```text
natural-language / structured requirement
  -> requirement normalization
  -> governed evidence retrieval
  -> deterministic engineering calculations
  -> analytic gear geometry and parametric CAD
  -> report, geometry and engineering audit
  -> bounded change proposal
  -> complete regression run
  -> human approval
```

## Interactive engineering workbench

The `web/` directory is a zero-dependency deployable product demo. It includes:

- CAD-style project tree and property panels;
- analytic involute gear-pair visualization;
- live ratio, module, load, stress, shaft and bearing screening;
- critical release gates;
- Agent execution trace;
- design JSON export.

Open `web/index.html`, serve the repository with any static server, or deploy through the included `vercel.json`.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e .[dev]
gearbox-cad-agent design \
  --input examples/design_request.json \
  --output artifacts/demo
```

Generated files:

```text
artifacts/demo/
├── design_result.json
├── cad_parameters.json
├── gear_mesh_preview.svg
└── engineering_report.html
```

Run quality checks:

```bash
ruff check src tests scripts
pytest -q
node --check web/app.js
```

## Optional services

### API

```bash
pip install -e .[api]
uvicorn gearbox_cad_agent.api.app:app --reload
```

```http
POST /api/v1/designs/preview
GET  /health
```

### CadQuery STEP/STL generation

```bash
pip install -e .[cad]
```

`CadQueryBackend` generates involute pinion/gear solids, bores, two shafts, separate STEP files, a STEP assembly and an STL preview. Formal profile shift, backlash, crowning, tip relief and manufacturing tolerances remain future verified capabilities.

## Repository structure

```text
src/gearbox_cad_agent/
├── agents/          deterministic workflow and future LangGraph state contract
├── api/             optional FastAPI service
├── audit/           release gates and design findings
├── cad/             CAD backend protocol and CadQuery implementation
├── calculations/    gear, load, strength, shaft, bearing and involute geometry
├── domain/          versioned engineering data contracts
├── rag/             traceable local retrieval and production RAG interfaces
└── reporting/       SVG and HTML engineering bundle generation

knowledge/public/    repository-authored public engineering summaries
web/                 deployable CAD-style interactive workbench
tests/               deterministic, geometry, workflow, report and web tests
docs/                architecture, product requirements, research and roadmap
```

## Engineering boundary

V0.2 is a strong preliminary design and product demonstrator, not a manufacturing approval tool. A critical release gate remains active until the following are implemented and independently verified:

- licensed-edition ISO 6336 / AGMA / JIS root and pitting calculations;
- dynamic, load-distribution, life, reliability and material-quality factors;
- scuffing, lubrication and thermal checks;
- shaft fatigue, deflection, critical speed, shoulder and keyway concentration;
- catalog bearing selection, fits, clearance, speed and lubrication;
- backlash, profile shift, tip relief, crowning and quality grade;
- housing casting, stiffness, fastener, sealing and lubrication design;
- engineering drawing, GD&T and manufacturing review.

The software makes this limitation visible in output instead of silently presenting a preliminary result as production-safe.

## Target production stack

| Layer | Production direction |
|---|---|
| Workflow | LangGraph persistence, retry and human approval nodes |
| Retrieval | LlamaIndex/Haystack + Qdrant hybrid retrieval + multilingual reranking |
| Engineering | versioned Python calculators, rule packs and golden cases |
| CAD | CadQuery/build123d + Open CASCADE geometry validation |
| Drawings | FreeCAD TechDraw and drawing-rule audit |
| Backend | FastAPI, PostgreSQL, object storage and job workers |
| Frontend | Next.js, TypeScript and three.js CAD workbench |
| Observability | OpenTelemetry plus complete design/evidence/artifact provenance |

## License and standards

Repository code is MIT licensed. Standards and commercial handbooks remain subject to their own licenses. The public repository stores metadata, original summaries, rule IDs and citation pointers—not unauthorized standards text.
