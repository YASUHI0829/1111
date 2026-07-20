# Open-source and product landscape (research snapshot: July 2026)

## Recommended open-source stack

| Component | Role | License family | Engineering judgment |
|---|---|---|---|
| LangGraph | persistent stateful Agent orchestration | MIT | strong fit for retryable workflows and human approval |
| LlamaIndex | ingestion, retrieval and evidence plumbing | MIT | useful integration layer; keep domain logic outside |
| Haystack | alternative explicit RAG pipelines | Apache-2.0 | attractive when pipeline transparency is preferred |
| Qdrant | vector and hybrid retrieval service | Apache-2.0 | production-friendly filters and API |
| BGE-M3 / BGE reranker | multilingual embedding and reranking | model-specific open license | suitable for Chinese/Japanese/English standards metadata |
| CadQuery | Python parametric CAD | Apache-2.0 | best MVP entry point for versioned CAD-as-code |
| build123d | alternative Python CAD DSL | Apache-2.0 | ergonomic alternative worth benchmarking |
| FreeCAD / TechDraw | open CAD platform and drawings | LGPL family | valuable for drawings and UI prototypes |
| Open CASCADE | B-Rep kernel and CAD exchange | LGPL with exception | geometry authority layer; integration complexity is higher |
| pythonOCC | Python access to OCCT | LGPL | useful for STEP inspection and geometry validation |

## Commercial reference products

| Product family | Capability to learn from | Limitation for this project |
|---|---|---|
| SOLIDWORKS API + Design Checker | deep feature/drawing automation and rule checks | Windows and license/platform lock-in |
| DriveWorks | mature rule-driven product configuration | tightly connected to SOLIDWORKS ecosystem |
| Autodesk Fusion API | scripting and cloud-connected workflows | platform dependency and API boundary |
| Onshape FeatureScript | cloud-native parametric feature language | cloud/platform dependency |
| Elysium validators | CAD and drawing validation as a product category | closed and enterprise-priced |
| CADENAS/PARTsolutions | standard part and supplier data governance | commercial data licensing |

## Research frontier

The frontier is not replacing the CAD kernel with an LLM. The practical direction is:

- LLM-generated or selected parametric programs;
- verifier-guided CAD generation;
- iterative execution, rendering, comparison and repair;
- multimodal interpretation of drawings and screenshots;
- graph-based product knowledge;
- tool protocols/MCP-like capability discovery;
- simulation and optimization as callable engineering tools;
- provenance-aware retrieval and rule execution;
- constrained change proposals with automatic regression tests.

## Product differentiation

The defensible product is the closed loop:

`requirement -> evidence -> deterministic design -> CAD -> drawing -> validation -> bounded repair -> approval`

Not merely “chat with CAD”.

## Primary sources

- https://docs.langchain.com/oss/python/langgraph/overview
- https://developers.llamaindex.ai/python/framework/
- https://docs.haystack.deepset.ai/docs/intro
- https://qdrant.tech/
- https://cadquery.readthedocs.io/
- https://github.com/gumyr/build123d
- https://www.freecad.org/
- https://wiki.freecad.org/TechDraw_Workbench
- https://dev.opencascade.org/doc/overview/html/
- https://github.com/tpaviot/pythonocc-core
- https://help.solidworks.com/
- https://aps.autodesk.com/developer/overview/autodesk-fusion-api
- https://cad.onshape.com/FsDoc/
