# Refinement of modified quasichemical liquids

This draft extends the applicable steps of `orchid-calphad-fit@2.1.2` to a published MQM model. It references that protocol by SHA-256 rather than copying its steps. The published DAT replaces the one-shot construction only for this refinement route. Source reproduction precedes any fit, and the result remains a thermodynamic description whose ranking considers the complete phase diagram.

The general protocol schema has no general-to-general `instantiates` field. The existing `inputs`, `rationale`, `standards`, `decisions` and `limitations` fields therefore carry this reference and its scope. No schema field or scientific property code is added. A specific assessment must bind executable tools, inputs, numerical tolerances, parameter scope, budgets and decisions before running. The base's exclusions, uncertainties, trajectory records, pure-element checks and thermodynamic ranking remain applicable. Its SQS, MD and RK construction are not part of a published-MQM refinement, and its CEF-specific commands cannot silently replace MQM equilibria.

| MQM step | Applicable base steps |
|---|---|
| screen_mqm | read_established_practice, write_plan, reproduce_reference |
| pin_mqm | verify_build, evidence_ledger |
| reproduce_mqm | reproduce_reference, physics_checks |
| ready_mqm | build_datasets, partial_tielines, exclusions_every_state, classify_certainty, weights_from_sigma, data_consistency, evidence_ledger |
| objective_mqm | check_gradients, weights_from_sigma |
| compound_scope | topology_moves, ambiguous_structures |
| local_mqm | fit_liquidus, fit_thermo, fit_solid, polish_starts, record_trajectory |
| global_mqm | global_search, record_trajectory |
| rank_mqm | pick_liquidus, pick_thermo, pick_solid, physics_checks |
| writeback_mqm | tdb_header, specific_protocol, dashboard, crate, independent_rerun, orchid_intake |

The current baseline uses Brandon Bocklund's fast implementation of Courtney Kunselman's gradient method in ESPEI, with explicit model forwarding and a PhaseForgePlus equilibrium objective. Absolute HM and SM can be used when ModelMQMQA does not implement mixing references, provided the corresponding pure references and their covariance are carried through the transformation. A saturated activity constrains chemical potentials and a supporting plane. It does not supply the unreported bulk composition of a two-phase state.

For the completed Bi–Na experiment, the source compounds were unchanged in the six-parameter liquid-only branch. A separate branch tested compound energy shifts with finite uncertainty anchors. Those variants improved the scalar objective but destabilized BiNa against a balanced Bi + BiNa3 mixture. The liquid-only branch was therefore selected provisionally, while the residual misses and the compound variants remain in the record. This is a comparison of model scopes, not a claim that uncertain compounds are exact. A compound that participates in refinement is sigma-anchored and is never treated as fixed merely because it is described as held.

Global refinement now requires both basin hopping and dual annealing, with analytic gradients in their local solves and more than one seed. Declare either wall time or hops (annealing iterations) before each run and record the amount spent. An additional evaluation limit is allowed, but a limit is never extended after looking at its result. The historical Bi–Na run used short exploratory budgets, and its annealing stopped on evaluation limits. Its record must not be relabelled as a completed future production search or proof of a global minimum.

The continuation registered a fresh `bina-mqm-fit@0.3.0` assessment through SAGE under `orchid-calphad-fit@2.1.2`. Four decision responses preserve the source judgements as agent interpretations, and two documented step additions support 15 retrospective run cards. This registration is distinct from the branch's `bina-mqm-fit@0.1.0-draft`, which instantiates the new MQM family. The original branch cards retain their preparation-time metadata; hash-linked registration copies use the server's specific protocol and resolve external pointers locally. No fit was launched.

SAGE validates the registration without errors and verifies 38 file references without mismatches or missing files. These checks cover the draft and its registered references, while the 155 external historical files remain separately hash-verified. The final artifact is still the server's pending TDB placeholder. Its evidence builder gathers six invariant dataset files, nine states and ten observation IDs, which do not replace the historical 150-record readiness overlay or its exclusions. All 150 original observation IDs recompute through `compute_ids`; existing state IDs were preserved without reissuance.

The server rejects a new general family because `propose_general_change` has no create-family operation. Reproduction planning also fails to resolve the fresh assessment, including when its current protocol is supplied by path. These tested limitations and the required server capabilities are described in [the SAGE findings](mqm-sage-findings.md). The general family remains files on this branch, and the registered specific draft remains a partial workflow pending those capabilities. No server state was edited directly.

Remaining scientific limits are MQM global-minimum initialization, encoded-constituent support in PHYS-PD, and the unmerged local ESPEI/PhaseForgePlus changes. The retained proposal text says nothing was posted; a later brief names PhaseForgePlus issue 168 and an ESPEI PR 268 comment. Offline evidence does not establish their current upstream status. The uTDB form is not parsed by pycalphad. D. Shin's MQM fork is an alternative engine that must be pinned and checked independently; its results do not silently replace the build used by the recorded Bi–Na run. The ionic cation:neutral,neutral correction belongs to the two-sublattice ionic route and is not an MQM parameter correction.
