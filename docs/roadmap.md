# Engineering roadmap

## M0 — Repository and contracts

- domain models and JSON Schema;
- calculation tool protocol;
- CAD backend protocol;
- evidence and finding schema;
- CI, linting and golden test harness.

## M1 — Standard-compliant calculation core

- unit system;
- gear geometry and ratio design;
- bending/contact strength calculators;
- shaft combined loading and fatigue;
- key and spline checks;
- bearing reactions, life and candidate selection;
- golden cases from legally usable references.

## M2 — Knowledge and RAG

- standard metadata catalog;
- licensed document ingestion;
- hybrid retrieval and reranking;
- version/supersession filtering;
- evidence UI;
- retrieval benchmark and counterexample set.

## M3 — Parametric CAD

- involute spur gear generator;
- shafts, shoulders, keyways and bearing seats;
- simplified housing and covers;
- assembly coordinate system;
- STEP/STL and preview export;
- geometry validity and interference checks.

## M4 — Drawings and review

- FreeCAD TechDraw templates;
- view planning and scale selection;
- title block and BOM;
- dimension coverage rules;
- fit/tolerance notes;
- PDF/DXF export;
- drawing regression snapshots.

## M5 — Agent closed loop

- LangGraph persistence;
- bounded repair actions;
- failure taxonomy;
- automated re-run and diff;
- human approval gates;
- full provenance and replay.

## M6 — Platformization

- multi-project workspace;
- team roles and approvals;
- private enterprise rule packs;
- plugin/MCP-style tool registry;
- SolidWorks/Fusion/Onshape adapters;
- simulation and optimization adapters.
