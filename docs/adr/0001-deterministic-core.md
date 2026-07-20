# ADR-0001: Keep engineering calculations deterministic

## Status

Accepted.

## Decision

Numerical design, unit conversion, standard lookup results, geometry validation and release gates must be implemented as versioned deterministic tools. LLMs may select tools, map inputs, explain results and propose bounded changes, but may not silently replace missing formulas or checks.

## Consequences

- more initial engineering implementation work;
- much stronger testability and auditability;
- easier certification and enterprise adoption;
- model upgrades do not change core numerical answers unexpectedly.
