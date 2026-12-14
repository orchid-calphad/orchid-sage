# Uncertainty quantification of an accepted CALPHAD model

`orchid-calphad-uq@1.0.0` · general protocol · status **draft** · licence CC-BY-4.0

> Version 1.0.0 approved by the PI on 14 December 2026. The eight-stage method is retained from the draft and its rationale. Required run-card settings have no invented defaults. Formal parameter declarations remain unresolved because the current schema requires default. No UQ calculation or model release is certified.

## Purpose

multi-mode MAP with Laplace-mixture uncertainty, PSIS-checked; a separate UQ family depending on the accepted fit.

## Inputs

- **accepted_fit** — Accepted fit, objective, model and fit protocol/version ()
- **orchid_evidence** — Evidence snapshot used by the accepted fit ()
- **run_card** — Run card supplying every required setting without an implicit default ()
- **base_protocol** — Base protocol orchid-calphad-fit@2.3.0 ()
  - `protocols/general/orchid-calphad-fit@2.3.0.yaml` (sha256 `1e9db70ead08f86c…`, local) — Base protocol orchid-calphad-fit@2.3.0

## Uncertainty quantification after an accepted fit

### Required run-card parameters

Every per-system entry below is required for its dependent item and has no general default. Cr-Ni entries are examples of its recorded values, not settings for another system. A missing entry stops its dependent item.

| Required parameter or binding | Meaning | Cr-Ni record and qualification |
|---|---|---|
| Coordinate scales | Ordered scale vector defining q = theta / scale, with the parameter order and units. | Cr-Ni: crni.py, NAMES and SCALE; VV0000 through VV0009, alternating 1000.0 and 1.0. run_phase5.py passes crni.SCALE into Laplace. These are Cr-Ni scales only. |
| Curvature resolution | Assessment-specific finite-difference resolution in the declared scaled coordinates, with its evidence. | Cr-Ni: phase5b/run_card.json, laplace.resolution_q = 0.1; run_phase4.py, FD_RESOLUTION. No transferable resolution is established. |
| Mode-tolerance vector | Ordered tolerances for the maximum absolute parameter difference divided by tolerance; distinct when this exceeds one. | No matching Cr-Ni phase-5b vector is established. Its historical grouping used scaled distance and topology. The earlier paper-fit vector is not substituted; this item remains unresolved. |
| Draw count | Number of joint parameter draws from the Laplace mixture. | Cr-Ni: phase5b/run_card.json, draws.count = 1200. |
| Component pool | Per-component classifier pool used by the declared drawing implementation. | Cr-Ni: phase5b/run_card.json, draws.component_pool = 600; run_phase4.py passes COMPONENT_DRAW_COUNT as component_draws. |
| Draw seed | Random seed for the joint mixture draw operation; distinct from optimizer seeds. | Cr-Ni: phase5b/run_card.json, draws.seed = 20261113; run_phase4.py passes RANDOM_SEED as rng. |
| PSIS implementation and settings | Implementation/version and source pin, relative efficiency and normalization settings used on the declared draw population. | Cr-Ni: evidence/arviz_environment.json records ArviZ 0.23.4 and the psislw source hash; code/analyze.py calls psislw with reff=1.0 and normalize=True. METHODS.md bases reff on independent draws. These are Cr-Ni settings only. |
| Escalation budget, settings and completion criteria | Declared budget and settings for short gradient HMC/NUTS if required; full MCMC requires a PI decision. | No numerical Cr-Ni escalation budget or completion criterion is established in the inspected PSIS record. Keep this item unresolved if escalation is needed. |
| Propagation grid and observable domain | Grid, observables and domain used to classify and propagate the joint draws. | Cr-Ni: run_phase4.py, TT = arange(800.0, 2201.0, 5.0); the archived propagation.json reports 5 K grid resolution. The separate analyze_gap.py uses 600–1800 K in 5 K steps for gap diagnosis and 800–2200 K in 5 K steps for classification; these distinct domains are not a common default. |
| Interval convention | Quantile levels and estimator for the reported observable intervals. | Cr-Ni: code/analyze.py uses 5/50/95 percentiles for plain draws and inverted_cdf weighted quantiles for PSIS; METHODS.md records that distinction. |
| Objective reproduction tolerance and rule | Declared comparison of the reconstructed target to its archived value, fixed before evaluation. | The Cr-Ni PSIS receipt reports exact equality; it does not establish a general tolerance or allowance. The draft leaves this required item unresolved. |
| Local search and global-search settings | Local starts, optimizer settings, convergence criteria, seeds and fixed primary global budgets, with spent budgets retained. | Cr-Ni: phase5b/run_card.json, seed_manifest, local_protocol and global_protocol_10c. Historical single-seed exact-call budgets do not establish compliance with the general multiseed and primary-budget requirements. |
| Numerical reproduction and propagation-validation tolerances | Declared comparison tolerances, including observable-by-observable validation of first-order propagation. | The draft does not establish accepted observable-by-observable first-order validation or its tolerances for phase 5b. Historical acceptance_7_2 comparisons are not substituted for that validation. |
| Accepted fit and release bindings | Released model DOI and hash, its SAGE protocol/version and Database Report; ordered parameters, fitted likelihood and priors, evidence IDs/hashes and code/environment pins; living lineage, next model version and packaging-protocol version. | The draft records outstanding historical identity and membership bindings. The present general-protocol preparation does not assign those model-specific identifiers. |

The Hessian relative steps remain 0.001 and 0.003 times max(1, absolute scaled coordinate), as stated in the draft and the curvature playbook. They are recorded in phase5b/run_card.json under laplace.relative_steps_q. The draft does not list them among the unbound per-system settings, so this preparation does not turn them into a new free parameter. The general limit of three repaired soft directions, signed scan distances 0.3/1/3, and k-hat thresholds 0.5/0.7 also remain unchanged.

### Known gaps, to be decided by the PI as protocol changes

- More than three soft directions at a mode. The existing repair limit remains unchanged; no extension or replacement proposal is defined here.
- A coefficient held at a unary-limit bound. Treatment of its uncertainty is not defined here; no boundary distribution or unconstrained Gaussian is supplied.

The existing unresolved PSIS cases also remain open: exactly k-hat 0.7, undefined k-hat, conflicting overall and per-mode diagnostics, and numerical completion criteria for short HMC/NUTS chains. This preparation does not resolve them.

### 1. Bind the accepted fit (`bind_accepted_fit`, numerical)

Prerequisite: a UQ protocol runs only on an ORCHID TDB, meaning a released ORCHID model file (TDB or DAT) with its own SAGE protocol and Database Report. Bind that released version (its DOI, its protocol and version, its model-file hash). A fit that is not an ORCHID TDB with its own protocol is first released as one; otherwise this protocol does not start.

Uncertainty belongs to the thermodynamic model and the evidence used to fit it. Bind the accepted model artifact and ordered parameter vector, the complete log posterior including the likelihood and priors as fitted, the evidence snapshot with its existing ORCHID identifiers and file hashes, and the fit protocol and version. Retain the code and environment pins needed to reconstruct that objective. Evaluate it at the accepted parameters and compare it with the archived value within a tolerance declared in the run card before evaluation. The objective-reproduction tolerance is a required parameter with no general default; a missing tolerance stops this item.

This binding preserves the historical target. Current fits and priors must obtain uncertainties from the ORCHID schema; missing quantities must not be filled. These requirements do not justify changing an accepted historical target while claiming to reproduce it. Differences between that target and current policy must remain visible for coordinator disposition. For the Cr-Ni result: fit the observed evidence, report topology probabilities and the metastable gap, and never tune toward a topology probability or an extra gap-margin target.

Required run-card parameters with no default: objective reproduction tolerance and rule; accepted model and ordered parameters; fit protocol/version; likelihood and priors; evidence IDs and hashes; code and environment pins.

- **Inputs:** `input:run_card`, `input:accepted_fit`, `input:orchid_evidence`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `accepted_fit` Bind the accepted fit result
- **Decision rule:** Stop binding when required identity, input hashes or reproduction settings are missing; preserve the fitted target. — **decided by** not separately specified for this procedural rule
- **Gates:** G7_inputs_hashed
- *Rationale:* docs/uq_protocol@1.0.0.md: Bind the accepted fit

### 2. Search and distinguish modes (`modes`, numerical)

Run the declared multistart local optimization with analytic gradients, then basin hopping and dual annealing with analytic gradients in their local steps. Declare a fixed primary budget before each global run: wall time or hops for basin hopping, wall time or iterations for dual annealing. Record the budget spent without extending it after seeing results, together with seeds, evaluation limits, step sizes, temperatures, endpoints and objective values. Compare more than one seed before calling a basin best. The local settings, global budgets and seeds are required run-card parameters; the general family assigns no numerical defaults to them.

Use the parameter-tolerance rule in `orchid-calphad-fit@2.1.2` and later: two eligible endpoints are distinct when the maximum of the absolute parameter differences divided by their declared tolerances exceeds one, irrespective of their objective difference. Retain the best objective within a group. The ordered tolerance vector must be supplied from established repeated-run evidence; it has no transferable numerical default. Preserve failed and nonstationary endpoints. Search and eligibility diagnostics do not establish global completeness, and thermodynamic fit quality remains a ranking rather than a numerical pass/fail gate.

Required run-card parameters with no default: local starts, seeds, optimizer settings and convergence criteria; each global run budget and settings; ordered mode_tolerances. Multiple seeds, fixed budget and spent-budget reporting are required.

- **Inputs:** `input:run_card`, `bind_accepted_fit.accepted_fit`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `modes` Search and distinguish modes result
- **Decision rule:** Retain every endpoint and declared budget; group eligible endpoints by max_i |delta theta_i|/tol_i > 1. Do not claim historical compliance without proof. — **decided by** not separately specified for this procedural rule
- **Gates:** modes
- *Rationale:* docs/uq_protocol@1.0.0.md: Search and distinguish modes

### 3. Approximate local curvature (`laplace`, numerical)

At every eligible mode, measure the Hessian of the negative log posterior by central differences of the analytic gradient in recorded scaled coordinates. The phase-5b run card establishes relative steps of 0.001 and 0.003, multiplied by the maximum of one and the magnitude of the scaled coordinate. Symmetrize the small-step Hessian and retain asymmetry, disagreement between the two steps, nonfinite probes, original eigenvalues and the repair profiles. The coordinate scales and the assessment-specific curvature resolution are required parameters without general defaults; the recorded resolution of 0.1 belongs to the Cr-Ni scaling.

The UQ playbook and phase-5b evidence establish a maximum of three soft directions to repair. An unresolved direction is nonpositive, no larger than its directional step disagreement, or below the recorded resolution. Scan the softest unresolved eigenvectors at signed distances 0.3, 1 and 3. If D(s) is the change in log posterior, the paired unit-step curvature is minus the sum of D(+1) and D(-1). Retain the original value and all scale comparisons. Do not clip a nonpositive curvature, increase the repair limit, or assign an ordinary Gaussian to a kink. Report modes without a trustworthy Gaussian explicitly. If no valid component remains, mixture weights and propagated probabilities are undefined.

Required run-card parameters with no general default: parameter scales, assessment-specific curvature resolution, numerical reproduction tolerances. Established 5b settings: steps 0.001 and 0.003; at most three soft-direction repairs; no covariance for kinks.

- **Inputs:** `input:run_card`, `modes.modes`, `bind_accepted_fit.accepted_fit`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `laplace` Approximate local curvature result
- **Decision rule:** Report a mode without a valid Gaussian; never force covariance or increase the three-direction repair limit. — **decided by** not separately specified for this procedural rule
- **Gates:** laplace
- *Rationale:* docs/uq_protocol@1.0.0.md: Approximate local curvature

### 4. Form the mixture and draw parameters (`draws`, numerical)

For every valid Gaussian component, use its Laplace evidence, with log weight equal to log posterior plus d/2 times log(2 pi), minus one half of the log determinant of the negative-log-posterior Hessian in the same parameter coordinates. Normalize these weights and report the height and volume terms separately. Scaled-coordinate calculations must carry the coordinate transformation consistently. Group duplicate endpoints before weighting so that repeated convergence does not multiply a basin's contribution.

Draw parameter vectors jointly from this mixture using a count and seed declared in the run card. Both are required parameters without general defaults. The Cr-Ni archive records 1,200 draws, component pool 600 and seed 20261113; these describe that run rather than a default for other systems. Center topology is not draw topology, and parameter-column permutation remains an explicitly labelled independence counterexample.

Required run-card parameters with no default: draw count, seed and any component pool. Laplace evidence determines the weights; no manual mode weights.

- **Inputs:** `input:run_card`, `laplace.laplace`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `draws` Form the mixture and draw parameters result
- **Decision rule:** Only valid components receive Laplace-evidence weights; no valid component means undefined mixture outputs. — **decided by** not separately specified for this procedural rule
- **Gates:** draws
- *Rationale:* docs/uq_protocol@1.0.0.md: Form the mixture and draw parameters

### 5. Check the approximation with PSIS (`psis`, numerical)

Evaluate the true log posterior at every mixture draw, preserving the objective bound in the first stage. Compute the proposal density from the same mixture means, covariances and weights, then obtain Pareto-smoothed importance weights from the posterior-to-proposal ratios. Report k-hat overall and per mode, effective sample size, and failed-evaluation counts and shares. Assign zero importance weight to a failed evaluation and account for that failure explicitly. The PSIS implementation and its settings must be pinned; unestablished settings remain required run-card parameters without defaults.

The declared diagnostic thresholds are 0.5 and 0.7: below 0.5 is good, the interval 0.5–0.7 is acceptable, and above 0.7 is unreliable. A completed diagnostic must identify its draw population and retain the plain Laplace and reweighted results together. Existing predictions may be reused only through their draw correspondence.

Required run-card parameters with no default: pinned PSIS implementation and settings. Diagnostic thresholds 0.5 and 0.7; overall and per-mode k-hat, ESS and failed evaluations must be reported.

- **Inputs:** `input:run_card`, `draws.draws`, `bind_accepted_fit.accepted_fit`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `psis` Check the approximation with PSIS result
- **Decision rule:** Evaluate all draws, assign failed evaluations zero importance weight, and report counts, overall/per-mode k-hat and ESS. — **decided by** not separately specified for this procedural rule
- **Gates:** psis
- *Rationale:* docs/uq_protocol@1.0.0.md: Check the approximation with PSIS

### 6. Decide whether escalation is required (`decision_rule`, judgement)

Report Laplace and reweighted quantities when k-hat is below 0.7. Above 0.7, mark the uncertainty unreliable and require short gradient-based HMC or NUTS chains started at the modes before release. Their budget and settings must be declared before execution, with no invented default. Full MCMC requires a PI decision. This protocol documents the escalation; it does not launch a sampler.

The strict-inequality rule does not settle the release action at exactly 0.7, the treatment of undefined k-hat, or which diagnostic controls release when overall and per-mode results disagree. Numerical completion criteria for the short chains are also not established. These remain open protocol questions. Their dependent release decisions stop until resolved; reporting the diagnostic evidence can continue.

Required run-card parameters with no default if escalation is needed: HMC/NUTS budget, settings and completion criteria. The k-hat branches use strict inequalities; equality, undefined diagnostics and conflicting mode/overall verdicts remain open.

- **Inputs:** `input:run_card`, `psis.psis`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `decision` Decide whether escalation is required result
- **Decision rule:** k-hat < 0.7: report Laplace and reweighted quantities. k-hat > 0.7: unreliable uncertainty; short gradient HMC/NUTS from modes required before release, with declared budget. Full MCMC only by PI decision. Stop unresolved boundary/aggregation cases. — **decided by** PI for full MCMC; coordinator for unresolved items; declared diagnostic decision rule otherwise
- **Gates:** decision_rule
- *Rationale:* docs/uq_protocol@1.0.0.md: Decide whether escalation is required

### 7. Propagate to thermodynamic observables (`propagation`, numerical)

Use the local first-order covariance J cov(theta) J-transpose, with Jansson derivatives, the ILR transform for vertex compositions, and zero cross-covariance for modular parameter subsets that were not fitted together. Retain within-mode covariance and between-mode variance. Validate this approximation observable by observable against the Cr-Ni phase-5b classified draws before use; where assemblages change within a mode or the posterior is irregular, retain draw-based propagation.

Use the PSIS weights for draw-based summaries, and report them beside the plain Laplace quantities. The reweighted draw distribution need not be Gaussian: do not identify an unchanged local Laplace covariance with its reweighted covariance. Declare the observable definitions, domains, interval convention and comparison tolerances in the run card. No missing numerical setting is supplied by this protocol. Failed PSIS diagnostics may still be described as unreliable diagnostics, but do not clear the release requirement.

Required run-card parameters with no default: observable definitions, domain, propagation grid, interval convention and validation tolerances. Preserve the exact draw correspondence and PSIS weights.

- **Inputs:** `input:run_card`, `decision_rule.decision`, `laplace.laplace`, `draws.draws`, `psis.psis`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `predictions` Propagate to thermodynamic observables result
- **Decision rule:** Validate first-order propagation observable by observable; use classified reweighted draws when assemblages change or the posterior is irregular. — **decided by** not separately specified for this procedural rule
- **Gates:** propagation
- *Rationale:* docs/uq_protocol@1.0.0.md: Propagate to thermodynamic observables

### 8. Name, version and package the result (`outputs`, deterministic)

The required name is “multi-mode MAP with Laplace-mixture uncertainty, PSIS-checked.” Apply the final qualifier only after the check exists, and report its verdict; it does not mean that the check passed. Do not call the result a “Bayesian fit” unless it was sampled. A one-component outcome remains a recorded outcome of the mode-search procedure.

The UQ result becomes a new version in the model's living lineage, preserving earlier versions, evidence hashes, code and environment pins, run cards and the change report. Ship it through `orchid-tdb-packaging` with its own Protocol section. The actual lineage, model version and packaging-protocol version must be established before release. This protocol assigns none of them.

Required identifiers, no invented assignment: living model lineage and next version; orchid-tdb-packaging version. A package Protocol section and change report are required.

- **Inputs:** `input:run_card`, `propagation.predictions`
- **Tool:** Declared run-card implementation (No executable command is supplied where its portable binding is not established.)
- **Results:** `package` Name, version and package the result result
- **Decision rule:** Release requires the established lineage/version, package and own Protocol section; no PSIS-checked label before completed diagnostics. — **decided by** not separately specified for this procedural rule
- **Gates:** outputs
- *Rationale:* docs/uq_protocol@1.0.0.md: Name, version and package the result

## Gates (hard)

- **G7_inputs_hashed** — every input and output that exists on disk is referenced with its sha256 and the hashes match (validate.py)
- **modes** — Retain every endpoint and declared budget; group eligible endpoints by max_i |delta theta_i|/tol_i > 1. Do not claim historical compliance without proof.
- **laplace** — Report a mode without a valid Gaussian; never force covariance or increase the three-direction repair limit.
- **draws** — Only valid components receive Laplace-evidence weights; no valid component means undefined mixture outputs.
- **psis** — Evaluate all draws, assign failed evaluations zero importance weight, and report counts, overall/per-mode k-hat and ESS.
- **decision_rule** — k-hat < 0.7: report Laplace and reweighted quantities. k-hat > 0.7: unreliable uncertainty; short gradient HMC/NUTS from modes required before release, with declared budget. Full MCMC only by PI decision. Stop unresolved boundary/aggregation cases.
- **propagation** — Validate first-order propagation observable by observable; use classified reweighted draws when assemblages change or the posterior is irregular.
- **outputs** — Release requires the established lineage/version, package and own Protocol section; no PSIS-checked label before completed diagnostics.

## Decisions

| date | who | decision | why | source |
|---|---|---|---|---|
| 2026-11-30 | agent (labelled) | Propose new family orchid-calphad-uq@0.1.0-draft from orchid-calphad-fit@2.3.0 | Propose a separate uncertainty-quantification family using established rules; unresolved settings remain required without defaults. | sage_mcp propose_general_change create_family; proposal only, not PI approval |
| 2026-12-14 | agent (labelled; preparing PI review) | Prepare version 1.0.0 for PI approval; retain the draft version unchanged. | Reconcile the readable rendering with the prerequisite already in the YAML and rationale; make required settings explicit; remove private rule references; list known gaps without resolving them. | Release preparation brief, 14 December 2026; approved by the PI on 14 December 2026. |
| 2026-12-14 | PI | Approve orchid-calphad-uq 1.0.0 as the standard uncertainty protocol for every ORCHID model. | Uncertainty quantification follows one standard protocol, as applied to Cr-Ni; cases it does not cover are decided as protocol changes, not as new analyses. | PI approval in the coordinator session, 14 December 2026 |

## Limitations

- The reuse review covers the three SAGE schemas, SCHEMA.md, dependency documentation, fresh-family creation, the fit protocol and the existing MQM instance. Existing input/file references, supply/result links, decision rules, tolerances, limitations and dependency descriptors carry this protocol. No schema field or scientific identifier is added. The parameter schema nevertheless requires `default`, and the renderer indexes that field. Required settings without defaults are consequently declared in the step text and required run-card input; their formal `parameters` entries remain unfilled pending a supported representation. This limitation is not a claim of machine-enforced completeness.

The Cr-Ni draft pins the accepted phase-5b archive and the available PSIS reproduction receipt. The phase-5b fit was accepted, while its historical grouping and global-search records predate the requirements above. The archive's one valid Gaussian, existing draws and historical covariance settings remain unchanged. Missing fit-protocol identity, evidence membership/version binding, final UQ artifact and living-lineage identifiers remain open rather than being borrowed from the earlier paper-fit protocol. PSIS outputs are bound when present; an in-progress draw log does not establish a completed PSIS result.
- This family does not inherit the fit step sequence. Its pinned base is a dependency and source of the declared mode-tolerance rule.
- Missing method settings, numerical tolerances, executable commands and scientific identifiers remain required; no machine enforcement or release closure is claimed.

## Citations

- orchid-calphad-fit@2.1.2 and orchid-calphad-fit@2.3.0, mode-tolerance rule.
- Cr-Ni phase-5b run_card.json and laplace/modes.json; run_phase5.py, run_phase4.py and crni.py.
- Cr-Ni PSIS check, 30 November 2026: METHODS.md, code/analyze.py and evidence/arviz_environment.json.
