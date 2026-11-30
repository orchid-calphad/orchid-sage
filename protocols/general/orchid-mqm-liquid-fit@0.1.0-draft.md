# ORCHID refinement of modified quasichemical liquids

`orchid-mqm-liquid-fit@0.1.0-draft` · general protocol · status **draft** · licence CC-BY-4.0

> Prepared for review. MCP confirms that creating this new general family is unsupported; it remains a branch draft. No assessment is launched by this document.

## Purpose

Refine a source MQM liquid with uncertainty-aware equilibrium residuals, fixed pure unaries and thermodynamic ranking, then reproduce its schema-3 and native DAT artifacts.

## Inputs

- **base_protocol** — Applicable steps of orchid-calphad-fit@2.1.2 ()
  - `protocols/general/orchid-calphad-fit@2.1.2.yaml` (sha256 `7e782887b184ecbf…`, public) — Referenced base protocol; unchanged
- **source_model** — Published DAT or reviewed schema-3 model with providers ()
- **orchid_evidence** — Source records, constraints and readiness overlay ()
- **unaries** — Unchanged pure-element references ()
- **implementation** — Pinned engine, serializer and objective patches ()

## Code

- **espei_grad** (git): https://github.com/cjkunselman18/ESPEI @ `9039ea215c8946ff6761528071db9e519f37dfb1`

## Environment

- **fit_env** (venv): <fit-env>; espei 0.8.11.dev82+g9039ea215

## Parameters

| parameter | default | unit | frozen | meaning | source |
|---|---|---|---|---|---|
| `global_budget` | null |  |  | Required per-run primary wall-time or hop/iteration budget declared before execution; evaluation caps recorded separately. |  |
| `global_seeds` | null |  |  | Declare and compare more than one seed before describing a best basin. |  |

## MQM additions to the referenced CALPHAD protocol

### 1. Screen phase coverage and numerical readiness (`screen_mqm`, judgement)

Inventory published MQM pair or quadruplet models and their ChemSage SUBG/SUBQ route. Resolve physical phase identities, including excluded phases and composition-set multiplicity, against every observed state. Record point-temperature liquidus and liquid-thermochemistry coverage separately from observation counts. Check model construction and equilibria on a declared coarse grid; test returned Gibbs energies against independently balanced phase mixtures. Rank preparation choices and record scoped gaps without discarding uncertain evidence. Record the system, complete phase set, T-x domain and chosen source.

- **Inputs:** `input:base_protocol`, `input:source_model`, `input:orchid_evidence`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Screen phase coverage and numerical readiness evidence [checks: Full observed present/excluded phase inventory, Point-temperature data coverage, Coarse-grid solved/unresolved counts and balanced-mixture witnesses]
- **Decision rule:** Record the selected interpretation, alternatives, reasons, uncertainty and evidence hashes; unresolved evidence remains visible. — **decided by** Assessment scientist; PI for reserved scientific changes
- *Rationale:* orchid-calphad-fit@2.1.2: read_established_practice, write_plan, reproduce_reference

### 2. Pin the model route and engine (`pin_mqm`, deterministic)

Bind the original DAT or reviewed schema-3 records and all providers by SHA-256. Preserve coordination numbers, constituent order, interpolation, model class, molar normalization, source branches and extrapolation domains. Pin the imported pycalphad build, version and ModelMQMQA implementation, gradient ESPEI baseline, both local patches, serializer and all custom objective code. Compare source semantics before admitting a different engine, including the MQM fork. Keep licence status and original-file hashes separate from a re-serialization. Record the route and engine decision.

- **Inputs:** `screen_mqm.record`, `input:source_model`, `input:unaries`, `input:implementation`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Pin the model route and engine evidence [checks: Every consumed file hashed, Actual imported module paths and versions recorded privately, No unreviewed CEF/RK conversion, Source licence/notice and domain retained]
- *Rationale:* orchid-calphad-fit@2.1.2: verify_build, evidence_ledger

### 3. Reproduce the published MQM model (`reproduce_mqm`, numerical)

Before fitting, reproduce source thermochemical and equilibrium checkpoints with declared reading tolerances. Check pure liquid limits, unary functions, stable pure-element phase sequences and melting points. Inspect dilute chemical potentials, interior states and high-temperature branches as well as energies. Compare native equilibrium with an independently minimized or balanced-mixture witness on the declared grid. Record mismatches and their domains; parser success and plausible Gibbs energies alone do not certify derivatives or global equilibrium.

- **Inputs:** `pin_mqm.record`, `input:source_model`, `input:unaries`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Reproduce the published MQM model evidence [checks: Source checkpoint comparison, Mandatory pure-element check, Dilute derivative and balanced-mixture checks, Failures and source extrapolations recorded]
- **Tolerance:** Declared source and numerical comparisons: absolute
- *Rationale:* orchid-calphad-fit@2.1.2: reproduce_reference, physics_checks

### 4. Prepare uncertainty and phase constraints (`ready_mqm`, judgement)

Apply the referenced evidence steps without changing source values. Use a reasoned overlay for resolved review flags and preserve original IDs, source correlation groups, uncertainty and unresolved alternatives. Supply exclusions at every observed state with the existing per-phase certainty tiers; use the recorded tier for both hinge onset and uncertainty. For unprinted pressure use 101325 Pa with basis assumed_default_1_atm_not_printed. Treat saturated-melt activities as chemical-potential constraints with their coexisting solid and branch evidence; retain unknown bulk composition. Record source reference states and any conversion covariance. Count every observation, including those a generic exporter cannot represent.

- **Inputs:** `reproduce_mqm.record`, `input:orchid_evidence`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Prepare uncertainty and phase constraints evidence [checks: Every observation accounted for, Exclusions at every state, Pressure basis recorded, No invented bulk composition, Overlay reasons and lineage retained]
- **Decision rule:** Record the selected interpretation, alternatives, reasons, uncertainty and evidence hashes; unresolved evidence remains visible. — **decided by** Assessment scientist; PI for reserved scientific changes
- *Rationale:* orchid-calphad-fit@2.1.2: build_datasets, partial_tielines, exclusions_every_state, classify_certainty, weights_from_sigma, data_consistency, evidence_ledger

### 5. Bind and check the equilibrium objective (`objective_mqm`, numerical)

Use gradient ESPEI through the pinned phase_models forwarding patch and persistent PhaseForgePlus equilibrium objective. Relax the MQM internal degrees of freedom: fixed CEF site occupancies do not represent equilibrium pair fractions. Where ModelMQMQA lacks mixing references, evaluate absolute HM/SM and explicitly transform observations or predictions using unchanged pure references. Preserve likelihood units, source uncertainty, covariance and normalization. Check analytic gradients against central finite differences at starts and endpoints, with step-size sensitivity away from phase switches; label nonsmooth cases. Freeze scaling, bounds and component accounting. Record any binary reduction as a scoped implementation, never as a universal MQM solver.

- **Inputs:** `ready_mqm.record`, `pin_mqm.record`, `input:implementation`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Bind and check the equilibrium objective evidence [checks: Model metadata reaches setup_context, Absolute/mixing reference equivalence, Termwise finite-difference checks, No lost observations or exclusions, Objective and patches pinned]
- **Tolerance:** Declared source and numerical comparisons: absolute
- *Rationale:* orchid-calphad-fit@2.1.2: check_gradients, weights_from_sigma

### 6. Record conditional compound freedom (`compound_scope`, judgement)

Start from the declared liquid-refinement scope. Refine compounds only when the evidence requires that additional scope, using shifts sigma-anchored to the published values with a documented finite uncertainty and sensitivity check. Held compounds in that branch remain variable, never fixed. Keep pure-element end-members outside all fitted vectors and copied from the source unaries. Preserve liquid-only and compound-variable alternatives with their separate model scopes and rankings.

- **Inputs:** `objective_mqm.record`, `input:unaries`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Record conditional compound freedom evidence [checks: Reason to vary compounds, Finite anchors and units declared, Pure parameters excluded, Alternatives retained]
- **Decision rule:** Record the selected interpretation, alternatives, reasons, uncertainty and evidence hashes; unresolved evidence remains visible. — **decided by** Assessment scientist; PI for reserved scientific changes
- *Rationale:* orchid-calphad-fit@2.1.2: topology_moves, ambiguous_structures

### 7. Run local analytic-gradient fits (`local_mqm`, numerical)

Follow the referenced liquidus, thermochemistry and solid-state sequence where applicable, with the MQM objective and several declared starts. Any combined-data historical or new variant needs an explicit deviation and its reason. Use Brandon Bocklund's fast implementation of Courtney Kunselman's gradient method in the pinned ESPEI build. Keep every start, endpoint, objective component, parameter vector and termination; check gradients and pure elements at every endpoint. Polish under the declared budget without silently extending it. No MCMC or HMC fit is permitted.

- **Inputs:** `compound_scope.record`, `objective_mqm.record`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Run local analytic-gradient fits evidence [checks: Several starts, Analytic gradients at both ends, Per-evaluation trajectories, Mandatory pure-element check, Budget/termination and all candidates retained]
- **Tolerance:** Declared source and numerical comparisons: absolute
- *Rationale:* orchid-calphad-fit@2.1.2: fit_liquidus, fit_thermo, fit_solid, polish_starts, record_trajectory

### 8. Refine with basin hopping and dual annealing (`global_mqm`, numerical)

Refine the locally selected result with both basin hopping and dual annealing, using analytic gradients in every local solve. Before each run freeze the seed, bounds, stepsize, temperature, local settings and a primary fixed wall-time or hop budget (iterations for annealing); record additional evaluation caps separately. Stop at the declared limit and never extend it after seeing results. Compare more than one seed, retain distinct minima and their objective values, and report failed or capped runs. Agreement across short searches supports only the explored domain; these optimizers are not posterior samplers.

- **Inputs:** `local_mqm.record`, `param:global_budget`, `param:global_seeds`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Refine with basin hopping and dual annealing evidence [checks: Both global methods, Multiple seeds compared, Budget declared and spent recorded, Distinct minima by declared parameter/prediction separation, No posterior or exhaustive-global claim]
- **Tolerance:** Declared source and numerical comparisons: absolute
- *Rationale:* orchid-calphad-fit@2.1.2: global_search, record_trajectory

### 9. Rank complete thermodynamic descriptions (`rank_mqm`, judgement)

Rank candidates rather than apply scientific pass/fail cutoffs. Report residuals by kind on common populations, whole-diagram phase fields, invariants, excluded-phase violations, spurious phases by temperature and their physical severity, pure-element checks and solver health. Inspect diagrams and balanced-mixture witnesses; preserve unresolved cells and unmatched records. Attempt PHYS-PD on the native model; if encoded constituents prevent execution, retain its failure and state the exact domain and limits of the substitute checks. Prefer a reasonable complete diagram over an objective improvement that destabilizes a supported compound. Record the pick, alternatives and remaining misses.

- **Inputs:** `global_mqm.record`, `reproduce_mqm.record`, `ready_mqm.record`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Rank complete thermodynamic descriptions evidence [checks: Whole map inspected, Residual denominators and misses retained, Spurious phases by temperature, Mandatory pure-element and solver checks, PHYS-PD outcome or scoped substitute]
- **Decision rule:** Record the selected interpretation, alternatives, reasons, uncertainty and evidence hashes; unresolved evidence remains visible. — **decided by** Assessment scientist; PI for reserved scientific changes
- *Rationale:* orchid-calphad-fit@2.1.2: pick_liquidus, pick_thermo, pick_solid, physics_checks

### 10. Write schema-3 records and DAT, then reload (`writeback_mqm`, numerical)

Write the refined schema-3 parameter records and native ChemSage DAT with source citation, parameter provenance, unchanged unaries and source domains. Use the pinned orchid-extract parameter route or the explicitly pinned precursor used by the historical run. Reload the full multiphase DAT and schema-3 emission, reproduce pure limits, properties and equilibrium checkpoints, and retain serialized differences with units and tolerances. Write the specific protocol and run cards from actual records; pin every file, retain failed runs and prepare intake with existing ORCHID identifiers. Keep restricted originals outside the public copy. Independent reproduction and any release remain separate recorded steps.

- **Inputs:** `rank_mqm.record`, `input:implementation`
- **Tool:** Assessment-bound MQM implementation or recorded scientific review (Bind the executable and its hashes in the specific protocol before execution.)
- **Results:** `record` Write schema-3 records and DAT, then reload evidence [checks: Schema-3/native DAT reload, Pure unaries unchanged, Property and equilibrium comparison, Every run and file hash recorded, Restricted content excluded]
- **Tolerance:** Declared source and numerical comparisons: absolute
- *Rationale:* orchid-calphad-fit@2.1.2: tdb_header, specific_protocol, dashboard, crate, independent_rerun, orchid_intake

## Gates (hard)

- **identity** — Hash and build identity, complete record accounting and unchanged pure unaries are process checks; no residual or topology score is a fit pass/fail gate.

## Ranking criteria (soft)

- **thermodynamics** — Plausible energies, whole-diagram topology and spurious-phase severity by temperature, then quantitative residuals on common populations.

## Tolerances

- Pure-element provider bytes: byte_identical (Compare emitted energy functions numerically as well; bind units and thresholds in the assessment.)

## Decisions

| date | who | decision | why | source |
|---|---|---|---|---|
| 2026-11-29 | agent (documented interpretation for review) | Reference the applicable base steps and use a published MQM model in place of one-shot construction. | This task refines an existing source model; it does not generate an MLIP one-shot. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Keep thermodynamic ranking and scoped numerical checks distinct. | The Bi-Na compound alternatives improve the objective while producing unsupported low-temperature fields. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Leave required SAGE registration pending. | The tool layer rejected the initial read calls; no direct server invocation substitutes for them. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review; not PI approval) | Supersede the initial mcp_pending access limitation: register the fresh Bi-Na draft, source interpretations and 15 historical run cards through MCP; retain general-family and reproduction-planning findings. | Access now succeeds, but the server cannot create the new general identity and its reproduction resolver does not resolve the fresh assessment. | docs/mqm-sage-findings.md and docs/mqm-sage-receipts.json |

## Limitations

- General-to-general inheritance is represented by a pinned reference, not executable expansion.
- MQM global-minimum initialization is unresolved beyond tested scopes.
- PHYS-PD may fail on encoded MQM constituents; scoped substitutes do not claim a PHYS-PD pass.
- ESPEI model forwarding and PhaseForgePlus equilibrium objective remain local patches; upstream merge status is unverified offline.
- uTDB is not parsed by pycalphad.
- The Bi-Na binary constitutive reduction is not established for arbitrary SUBG/SUBQ multicomponent models.
- The general MQM family is not registered; a separate fresh Bi-Na registration validates but cannot yet be planned for reproduction.

## Citations

- Cao et al. (2014), CALPHAD 46, DOI 10.1016/j.calphad.2014.04.001
- ESPEI gradient update: https://github.com/PhasesResearchLab/ESPEI/pull/268
- PhaseForgePlus issue named by the preparation brief: https://github.com/dogusariturk/PhaseForgePlus/issues/168 (status unverified offline)
