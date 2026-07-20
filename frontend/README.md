# Frontend plan

Target stack: Next.js, TypeScript and three.js/react-three-fiber.

## CAD-style workspace

- left panel: project tree, design request, parts, calculations and artifacts;
- center: 3D viewport with section, measure, explode and comparison modes;
- right panel: properties, dimensions, materials, fits, evidence and audit findings;
- bottom panel: Agent state, retrieval evidence, calculation logs, errors and run diffs;
- top toolbar: project/version, rule pack, regenerate, export and approval state.

## Required screens

1. project dashboard;
2. requirement intake;
3. design run timeline;
4. calculation and evidence inspector;
5. 3D assembly workspace;
6. drawing workspace;
7. audit and remediation view;
8. run comparison and approval view.

The frontend must distinguish clearly between preliminary, verified and blocked outputs.