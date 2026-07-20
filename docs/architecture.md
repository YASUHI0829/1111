# Architecture

## 1. System boundary

The platform is an engineering workflow system. The LLM is a planner and explainer; it is not the source of truth for numerical design or geometry validity.

```mermaid
flowchart LR
  UI[CAD-like Web UI] --> API[FastAPI Gateway]
  API --> ORCH[LangGraph Orchestrator]
  ORCH --> RAG[Hybrid Retrieval Service]
  ORCH --> CALC[Deterministic Calculation Kernel]
  ORCH --> CAD[CAD Worker]
  ORCH --> AUDIT[Audit Engine]
  ORCH --> HUMAN[Human Approval]
  RAG --> QD[(Qdrant)]
  RAG --> META[(PostgreSQL)]
  CALC --> RESULT[Design Result]
  RESULT --> CAD
  CAD --> OBJ[(Object Storage)]
  CAD --> AUDIT
  AUDIT --> ORCH
  ORCH --> TRACE[(Run & Evidence Log)]
```

## 2. Agent roles

- **Requirement Agent**: converts user intent into a validated design request.
- **Knowledge Agent**: retrieves standards, internal rules and historical cases.
- **Design Planner**: chooses which deterministic calculators and CAD tools to call.
- **Calculation Agent**: invokes versioned numerical tools only; it does not invent formulas.
- **CAD Agent**: translates approved parameters into backend-neutral CAD commands.
- **Review Agent**: combines deterministic findings, geometric checks and retrieved evidence.
- **Change Agent**: proposes bounded parameter changes and triggers a full regression cycle.
- **Approval Agent**: pauses on critical findings or release gates for human sign-off.

## 3. State model

A run must persist at least:

- `run_id`
- `project_id`
- `design_request_version`
- `knowledge_snapshot_id`
- `rule_pack_version`
- `code_commit_sha`
- `model_provider/model/version`
- `retrieval_hits`
- `calculation_inputs/outputs`
- `cad_artifact_hashes`
- `audit_findings`
- `human_decisions`
- `parent_run_id`

## 4. Retrieval strategy

Use hybrid retrieval:

1. lexical/BM25 for standard numbers, symbols and exact terms;
2. dense retrieval for semantic intent;
3. metadata filters for jurisdiction, version, product type and validity dates;
4. cross-encoder reranking;
5. evidence deduplication and contradiction detection;
6. mandatory citation pointers in every engineering recommendation.

## 5. CAD abstraction

The domain layer emits a backend-neutral `CadParameterSet`. Backends implement:

- `build_part`
- `build_assembly`
- `export_step`
- `export_mesh`
- `generate_drawing`
- `validate_geometry`
- `detect_interference`

Initial backend: CadQuery. Drawing backend: FreeCAD TechDraw. Validation backend: OCCT/pythonOCC or CadQuery OCP.

## 6. Safety and release gates

Critical gates include missing standard-compliant strength checks, unresolved geometry errors, unavailable source evidence, inconsistent units, superseded standards and unapproved automatic changes.
