# Product Requirements Document

## Target user

- mechanical design students and researchers;
- small design teams needing repeatable preliminary gearbox design;
- companies building internal design automation with proprietary standards and rules.

## User problem

Mechanical preliminary design is fragmented across handbooks, spreadsheets, CAD templates and engineer experience. Existing automation often lacks evidence traceability, cross-tool orchestration and closed-loop review.

## MVP user story

Given power, speed, ratio, duty and life requirements, the user receives:

- normalized requirements;
- cited design basis;
- preliminary gear and shaft parameters;
- candidate component selections;
- a parametric 3D model and neutral CAD files;
- a review report with blocking issues and remediation paths;
- a complete audit trail.

## Functional requirements

### P0

- structured design input and validation;
- versioned deterministic calculation tools;
- rule/evidence schema;
- reproducible outputs;
- critical release gates;
- CI and golden-case tests.

### P1

- hybrid RAG and citation display;
- CadQuery STEP/STL generation;
- project workspace and run history;
- 3D preview;
- parameter diff and regeneration.

### P2

- bearing/key/fastener selection;
- assembly constraints and interference detection;
- FreeCAD TechDraw drawing generation;
- drawing-rule checks;
- bounded automatic correction.

## UI requirement

The main workspace should resemble an engineering CAD application:

- left: project tree, design requirements, parts and calculation nodes;
- center: 3D viewport and drawing tabs;
- right: properties, dimensions, fits, evidence and findings;
- bottom: Agent trace, calculation log, retrieval evidence, errors and diffs;
- top: project version, rule pack, knowledge snapshot, export and approval status.

## Non-functional requirements

- reproducible and auditable runs;
- explicit unit handling;
- no silent fallback from deterministic calculators to LLM guesses;
- no unrestricted code execution from model output;
- worker isolation for CAD processes;
- artifact content hashes;
- role-based approval for production release.
