# Knowledge governance

Do not commit unlicensed standards or manuals to this directory.

Recommended structure:

- `metadata/`: standard number, title, version, effective date, superseded status.
- `rules/`: executable YAML/JSON rules written from legally usable sources.
- `evaluations/`: retrieval questions, expected citations and counterexamples.
- `examples/`: public-domain or user-authored design cases.

Every executable rule should record:

- `rule_id`
- `source_document_id`
- `source_locator`
- `version`
- `applicability`
- `formula_or_condition`
- `units`
- `review_status`
- `reviewer`
