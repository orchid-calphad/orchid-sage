# Dependency projection prototype

The graph is generated from protocols and run cards; it is not maintained as a
second list. All edges point from a consumer to an input. Database `built_with`
links reach the specific protocol and its run cards; the protocol's
`instantiates` reaches the general version. `base_protocol` inputs introduced by
the proposed family-creation tool supply `extends`. Unary inputs supply
`uses_unaries`; evidence bundles supply `fitted_to`; code and environments supply
`computed_with`; other inputs and typed parent/subsystem inputs supply
`inherits_from`. An explicit file `dependency` descriptor overrides generic
input classification. Typed references to an existing database use its lineage
as id and exact artifact version and hash, so a binary-to-ternary dependency
participates in the same traversal.

The reuse audit checked SAGE's SCHEMA, all three JSON schemas, the protocol tools
and MCP code, the family-creation proposal, and ORCHID literature, ESPEI,
contribution, bibliography and TDB provenance definitions. Existing
`artifact.produced_by`, `instantiates`, `inputs[].files`, `inputs[].orchid`,
`evidence_selection.bundle`, `code`, `environment`, `run_sequence`, `supersedes`,
run-card inputs/outputs and TDB `parents` provide pins and most semantics.
TDB parents lack stable versioned lineage identity, while a run sequence records
executions. Only `artifact.lineage`, `artifact.version` and optional
`file_ref.dependency` are added. The descriptor reuses id/version/kind and
qualification concepts; it never duplicates the containing path/hash. The full
local schema-inventory receipt is retained with the proposal outside the repo.

Protocol identity is id@version and database identity is lineage@version.
Conflicting hashes at the same identity are refused. Legacy artifact identities
are explicitly provisional, and absent versioned files remain unresolved.
Evidence membership hashes cover sorted unique existing observation/state ids;
the actual input file hashes separately detect corrected values at unchanged ids.
Environment locks, commits and patch files are kept separate. A metadata hash is
not a hash of software build bytes. A literature-row hash pins the imported
assertion, not a complete parent model. Unknown versions and scoped requirements
remain explicit; source closure does not certify numerical reproduction.

Seven read-only MCP tools are exposed: `get_dependencies`, `get_dependents`,
`check_closure`, `find_stale`, `impact_of_change`, `check_dependency_cycles`,
`export_dependencies`. Export supports JSON and an escaped, standalone HTML
adjacency view. `node` is the exact key returned by export. `layer` can select
`sage` or `literature`. Cycles are checked iteratively, excluding provenance-only
citation edges from numerical cycles. Queries terminate even on cyclic input.

An impact event is `{old: NODE_KEY, new: {kind, id, version, sha256}, reason}`.
The replacement retains kind/id and has a new immutable version. The tool returns
one proposed board task per affected lineage with deterministic request ids,
affected historical versions and one shortest causal path per version. It writes no file and posts no
board task. The coordinator reviews and posts requests, then executes a new fit
through the protocol and records its change report. No dependency is overwritten.
`find_stale` uses supplied events and approved protocols' explicit `supersedes`
pins; a newer draft or a larger version alone does not establish supersession.
New evidence, protocol, unary, binary subsystem and patch revisions use the same
operation. The caller must explicitly disposition a documentation-only change.

By default, only checkout records are projected. An operator can set
`SAGE_DEPENDENCY_DOCUMENTS` to a JSON list of additional protocol/run-card paths.
`SAGE_DEPENDENCY_LITERATURE` names the imported edge JSON and optional
`SAGE_DEPENDENCY_PAPERS` its paper inventory. These configure record sources, not
a manually edited graph. External records remain local and are not automatically
copied, published or registered as new assessments. The import preserves every
edge's evidence status, requirement and numerical scope without exporting source
quotations. Graph exports can still contain local references and must remain
private until reviewed. The prototype does not create a new scientific gate.
