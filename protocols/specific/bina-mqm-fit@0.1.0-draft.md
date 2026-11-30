# Bi-Na refinement of the Cao 2014 MQM liquid

`bina-mqm-fit@0.1.0-draft` · specific protocol · status **draft** · licence CC-BY-4.0

> Historical experimental result documented for review. The separate fresh MCP registration bina-mqm-fit@0.3.0 holds 15 run cards and agent interpretations; reproduction planning remains blocked. No new fit was run.

## Purpose

Instantiate the MQM refinement method for the retained Bi-Na run, preserving its observations, scoped solver evidence, selected liquid-only result and less plausible compound alternatives.

## Instantiates

- `orchid-mqm-liquid-fit@0.1.0-draft` — `protocols/general/orchid-mqm-liquid-fit@0.1.0-draft.yaml` (sha256 `529c033b5bb46bec…`, public)

## Artifact

- ChemSage DAT: `../external-inputs/sha256/d856d44eb011d9db57ff87aa161d49c86d625e801557cf5b649055bba64ca544/refined-Bi-Na.dat` (sha256 `d856d44eb011d9db…`, restricted)
- produced_by `bina-mqm-fit@0.1.0-draft`

## Inputs

- **base_protocol** — Referenced base method ()
  - `protocols/general/orchid-calphad-fit@2.1.2.yaml` (sha256 `7e782887b184ecbf…`, public) — Referenced base protocol; unchanged
- **source_model** — Cao 2014 native source ()
  - `../external-inputs/sha256/1a3765b217a3764c230ee28351514fd4b4fdddc3ef5cc664ad34695153abec77/published.dat` (sha256 `1a3765b217a3764c…`, restricted) — Original Cao 2014 source DAT; licence not established for redistribution
- **orchid_evidence** — 150 preserved observations and readiness overlay ()
  - `../external-inputs/sha256/225a8225e7e51fa33dee7d3099995fc541c3ccbe6ff207a708eb4d4396ef16f3/observations-original.json` (sha256 `225a8225e7e51fa3…`, restricted) — data file read by the objective
  - `../external-inputs/sha256/717abb23ef59e328fe8d7e281b2df137e98c9b7fd1f8aa442cc85f1b40e06ec6/readiness-overlay.json` (sha256 `717abb23ef59e328…`, restricted) — data file read by the objective
  - `../external-inputs/sha256/7f0b1b11a05b47daa6f417f6d157ce4bffe0a4c29578a763107ea93cc5a2a6d2/frozen-scales.json` (sha256 `7f0b1b11a05b47da…`, restricted) — data file read by the objective
  - `../external-inputs/sha256/032087f3d174d1ec21cf8782b6f42d93a8d1dd3a85d566ee37be38e1db3f1f79/manifest.json` (sha256 `032087f3d174d1ec…`, restricted) — Retained campaign manifest
- **unaries** — Native Bi and Na unary expressions in the source DAT ()
  - `../external-inputs/sha256/1a3765b217a3764c230ee28351514fd4b4fdddc3ef5cc664ad34695153abec77/published.dat` (sha256 `1a3765b217a3764c…`, restricted) — Original Cao 2014 source DAT; licence not established for redistribution
- **implementation** — Historical code, patches, plans and retained results ()
  - `../external-inputs/sha256/0a72352fb03a381633c59b96213313227a6d3bc159e134bcf3d2c049d5cc3e60/espei-9039ea2-model-dispatch.patch` (sha256 `0a72352fb03a3816…`, local) — Local patch; upstream status not established offline
  - `../external-inputs/sha256/5b84f6d941f54e5859202623715e2e5521b0d771a9ff87d44ab4413b1a682200/phaseforgeplus-main-mqm-objective.patch` (sha256 `5b84f6d941f54e58…`, local) — Local patch; upstream status not established offline
  - `../external-inputs/sha256/5df631b3a789e320b63d0d6cc47966cac974239ea096e05b84ae200a5fbd7735/schema3-pinned-engine-admission.patch` (sha256 `5df631b3a789e320…`, local) — Local patch; upstream status not established offline
  - `../external-inputs/sha256/16c347de916ce3d34bc987afc5b6cbbab36d22081a6c0153c38183a77a0654d3/compound-anchor-high-plan.json` (sha256 `16c347de916ce3d3…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/02efd8ae7e3c6924e5405670dcc3c272c22a778088e4a6e145cafa0c04c94aa5/compound-anchor-low-plan.json` (sha256 `02efd8ae7e3c6924…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/f0634ebd835ffa991d33f9934c20532dfc7dddf8453587da28354f60f203019f/compound-anneal-plan.json` (sha256 `f0634ebd835ffa99…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/f0634ebd835ffa991d33f9934c20532dfc7dddf8453587da28354f60f203019f/compound-basin-plan.json` (sha256 `f0634ebd835ffa99…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/5a1f7c0035ec18fc1f496553b85106a14e2b506e11c2036492c23fb6a8c7df46/compound-corr-high-plan.json` (sha256 `5a1f7c0035ec18fc…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/db7670e21c8c6fc4feb38786e15a1ff41605a622af09ef200ff48ff12fee9afd/compound-corr-low-plan.json` (sha256 `db7670e21c8c6fc4…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/c28945dbfc30688ea1b398b4301d567f1517d085e7a3e83f43e882ee79a34f46/compound-fit-plan.json` (sha256 `c28945dbfc30688e…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/e754c01d194c36b51e78ece455b0d52a66549d8237e9bdbdc8f0aba21a9e78eb/compound-polish-plan.json` (sha256 `e754c01d194c36b5…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/d8a6263ae6f7080828f97c0144f8fd0af0e16a9c63a876bca2c1139983849ab7/fit-anneal-plan.json` (sha256 `d8a6263ae6f70808…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/11d19905e0021662989f3994fa6dc142d64b5ce7131885d3bd60f026cae56778/fit-anneal-seed7331-plan.json` (sha256 `11d19905e0021662…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/4c1d55e71d4e1e2ab5603e572d440c3e9cb5b705a0169fac6a5048e534c56e56/fit-basin-plan.json` (sha256 `4c1d55e71d4e1e2a…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/11d19905e0021662989f3994fa6dc142d64b5ce7131885d3bd60f026cae56778/fit-basin-seed7331-plan.json` (sha256 `11d19905e0021662…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/1ddca78def517a102db79a88270355c3c4e7c2afe31358c62dd85c4e82b93556/fit-local0-plan.json` (sha256 `1ddca78def517a10…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/1ddca78def517a102db79a88270355c3c4e7c2afe31358c62dd85c4e82b93556/fit-local1-plan.json` (sha256 `1ddca78def517a10…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/4c1d55e71d4e1e2ab5603e572d440c3e9cb5b705a0169fac6a5048e534c56e56/fit-local2-plan.json` (sha256 `4c1d55e71d4e1e2a…`, local) — Predeclared historical plan
  - `../external-inputs/sha256/65e93962b6ffe104fdc3b83a20cb568726983c4e4124196c2ee1d2056ba99fbc/fit-basin-liquid-schema3.json` (sha256 `65e93962b6ffe104…`, restricted) — Recorded result
  - `../external-inputs/sha256/f1ac55ba8b506102e718ff084804439f1c264f999408dfdb27f6593eba07260b/fit-basin-BINA_L10-schema3.json` (sha256 `f1ac55ba8b506102…`, restricted) — Recorded result
  - `../external-inputs/sha256/610b69d70186984b427fd630eb381b216b8fc4faa4ba77cb15cb7cf98a9b499f/fit-basin-BINA3_D018-schema3.json` (sha256 `610b69d70186984b…`, restricted) — Recorded result
  - `../external-inputs/sha256/ff9fd340fa32ad1e5be5d0cc59f96ecb80de3f949c253854d48908e5f8871fe9/rank-published.json` (sha256 `ff9fd340fa32ad1e…`, restricted) — Recorded result
  - `../external-inputs/sha256/8f8d881027693bde6e58ffda425fbb650837f4a8f58c489a0a486c20c11ff9f5/all-fit-ranking-inventory.json` (sha256 `8f8d881027693bde…`, restricted) — Recorded result
  - `../external-inputs/sha256/5cb2cf4628ae10c960556dcba9175d5fa6ab809b7d1649e07d791000e47641e9/shared-liquidus-comparison.json` (sha256 `5cb2cf4628ae10c9…`, restricted) — Recorded result
  - `../external-inputs/sha256/bef7e12e212c81970d03ea364c1ee4d1c459db95e55d275c835c341ee0c3d14d/whole-map-comparison.json` (sha256 `bef7e12e212c8197…`, restricted) — Recorded result
  - `../external-inputs/sha256/eb486a918ef6d2cb7d33da6f2d6c43c31d23984846c5429150b63cc9e6aade4c/baseline-model-checks.json` (sha256 `eb486a918ef6d2cb…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/d3d74ec38a503541d7bc647a1d3dec79169f45c1600eb4f2757c7eac3236c04b/selected-reloaded-diagram.json` (sha256 `d3d74ec38a503541…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/59cac34b7fc6a699f13b7bf4f8d67b106d17afb37577f17e3e65ed74c3792ef3/fit-basin-reload.json` (sha256 `59cac34b7fc6a699…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/2b48d12606fe30c2fd228e2d7e5a7aaa5801940205268f4e3c5ca5f556effa13/phase-domain-audit.json` (sha256 `2b48d12606fe30c2…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/f07c0fa8f12a228fea9664e5cd8689c0ad107dc2bc5d58891efbd66d35161ee4/exclusion-onset-correction.json` (sha256 `f07c0fa8f12a228f…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/13c4319feaa8f7ca6599393948b382cbb221055928f1423709311518f0e179bc/low-temperature-mixture-witness.json` (sha256 `13c4319feaa8f7ca…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/333b5479d8837fabcf62d3f6f76d0abec026a2a0e23370d0960ff23bfd56e3a1/final-environment.json` (sha256 `333b5479d8837fab…`, restricted) — Verification and retained limitation
  - `../external-inputs/sha256/032087f3d174d1ec21cf8782b6f42d93a8d1dd3a85d566ee37be38e1db3f1f79/manifest.json` (sha256 `032087f3d174d1ec…`, restricted) — Verification and retained limitation

## Code

- **espei_grad** (git): https://github.com/cjkunselman18/ESPEI @ `9039ea215c8946ff6761528071db9e519f37dfb1`
- **bina_implementation** (file_set):  — entry points: code/fit.py, code/compound_fit.py, code/compound_more.py, code/export_model.py

## Environment

- **fit_env** (venv): ; numpy 2.5.4, scipy 1.18.1, pycalphad 0.11.3.dev35+g9a6939dd2, symengine 0.13.0, matplotlib 3.11.2, sympy 1.14.0, espei 0.8.11.dev82+g9039ea215

## Overrides of the general protocol

| parameter | value here | general default | conforms | reason | source |
|---|---|---|---|---|---|
| fit_sequence | All 150 observations enter one combined liquid objective; then conditional compound alternatives. | Staged liquidus, thermochemistry and solid-state refinement | **no** | Retrospective record of the actual experimental run; no staged fit is invented. | Pinned plans and REPORT. |
| global_budget | Liquid basin hopping 6 hops; compound 3 hops. Liquid annealing maxiter 12 with maxfun 120; evaluation caps stopped explorations. |  | **no** | Short historical exploration, not a full production fixed-time/hops campaign; spent hop counts were not separately logged. | Pinned plans, code and endpoints. |
| compound_scope | Six liquid parameters in the selected branch; separate ten-parameter compound branches with finite anchors. |  | yes | Compound variants improve residuals but destabilize BiNa at low T; the liquid-only alternative retains its source solids without declaring them certain. | Pinned compound plan and balanced-mixture witness. |

## Evidence selection

- ORCHID: orchid-calphad/orchid-data @ `4712aec254cde031823194f201acce62a60e6bf2`; query: BI-NA experimental and invariant observations retained by the historical refinement
- manifest: `../external-inputs/sha256/032087f3d174d1ec21cf8782b6f42d93a8d1dd3a85d566ee37be38e1db3f1f79/manifest.json` (sha256 `032087f3d174d1ec…`, restricted)
- evidence digest `8d354bf2d4ca6474ffd3e5bae049f4a960d88ff0e2c4fefd224e9a59acd5f771` from `protocols/run_cards/bina-fit-basin.json` (sha256 `e17dcbaa8f7fca6d…`, public)

**Labelled interpretations**

- Saturated sodium activities: Coexisting chemical potentials with BiNa3; bulk composition remains unspecified; ambiguous branch retained. — Readiness overlay and objective code.
- Pressure and phase readiness: 101325 Pa assumed_default_1_atm_not_printed; 438 exclusion rows at all observed states, including diagram assumptions at confidence 0.5 and 100 J/mol-atom. — Readiness overlay.
- Two incomplete invariant assemblages: Na restored by source-supported overlay; originals unchanged. — Readiness overlay.
- Normalization and covariance: Absolute liquid HM minus unchanged pure references; source/kind/phase common-offset covariance with tau 0.25 times the minimum sigma, sensitivities 0.125 and 0.5. — Frozen scales, objective and plans.

**Single-reader records**

- All source-readiness interpretations: Single-reader flags and unresolved source dependence remain. Generic espei_ready false is not silently changed; this run uses a custom residual.

## Run sequence (failed attempts and side branches kept)

| run | step | status | starts | pick | from | summary |
|---|---|---|---|---|---|---|
| `bina-fit-local0` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-fit-local1` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-fit-local2` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-fit-basin` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; selected liquid-only branch |
| `bina-fit-anneal` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-fit-basin-seed7331` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-fit-anneal-seed7331` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound` | `local_mqm` | superseded |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-polish` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-basin` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-anneal` | `global_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-corr-low` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-corr-high` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-anchor-low` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |
| `bina-compound-anchor-high` | `local_mqm` | accepted |  |  |  | Recorded endpoint only; retained comparison, not a scientific pass |

## Acceptance target

Reproduction targets describe the retained provisional candidate, not scientific fit gates. Preserve expected source-model disagreements, misses and extrapolations. The selected peritectic is 709.97104 K against observed 717-719 K; one very dilute liquidus record has no stable match.

- Reloaded liquid GM and HM: absolute 3e-05 J/mol atoms
- Native full-DAT vs robust envelope at 28 sampled states: absolute 0.001 J/mol atoms
- Pure liquid function change: absolute 5e-11 J/mol atoms

## Reproduce

Consult the pinned REPRODUCE.md and bind hash-verified external inputs before execution. SAGE plan_reproduction was attempted for the fresh registration and failed to resolve it; no executable MCP replay plan is claimed.

Expected byte-identical: Pinned input files, source observations and original unaries

Not reproducible byte for byte:

- Original exact process timestamps and spent global hop counts were not separately recorded.
- No portable staged MCP replay has been validated; the original wrapper names its local interpreter and dependency fallback.
- The final objective has a documented tier-onset correction after the stored trajectories; replay of the final code is a corrected-objective rerun.
- Independent machine rerun and general MQM global-minimum certification remain pending.

## Decisions

| date | who | decision | why | source |
|---|---|---|---|---|
| 2026-11-29 | agent (documented interpretation for review) | Use Cao 2014 Bi-Na native SUBG model with LIQUID, BI(S1), BINA(S), BINA3(S), NA(S1). | It covers the observed physical phases; coarse native screening solves 28/28 states. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Retain the 50 by 101 comparison grid from 300 to 1180 K and the documented BiNa continuation above 800 K. | The native parser continues the terminal source branch; suspension would change the historical model. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Retain all 150 records, uncertainty and IDs through the overlay; use chemical-potential constraints for saturated activity. | This preserves the thermodynamic degrees of freedom without inventing a bulk composition. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Use the specialized logarithmic binary minimum and analytic envelope/implicit derivatives. | Earlier internal-coordinate attempts corrupted dilute potentials despite plausible energies. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Test finite compound anchors of 1000 J/mol atoms and 1 J/mol atoms/K, with factors 0.5 and 2. | The liquid-only branch worsened the peritectic/activity residuals; the conditional compound freedom was tested explicitly. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Select fit-basin provisionally, retaining the source model and all compound alternatives. | Compound polish lowers the objective to 74.0856 but produces unsupported Bi + BiNa3 at 300-440 K; the balanced mixture undercuts BiNa by 1719.04 J/mol atoms at 298.15 K. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Report PHYS-PD as incompatible and the global search as exploratory. | Encoded constituents abort PHYS-PD; short budgets and two-seed basin agreement cannot prove global convergence. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review) | Do not claim SAGE registration, issued IDs or an executed reproduction plan. | The required tool calls were denied before server access. | Assessment records and protocol preparation brief of 29 November 2026 |
| 2026-11-29 | agent (documented interpretation for review; not PI approval) | Supersede the initial mcp_pending access limitation: register the fresh Bi-Na draft, source interpretations and 15 historical run cards through MCP; retain general-family and reproduction-planning findings. | Access now succeeds, but the server cannot create the new general identity and its reproduction resolver does not resolve the fresh assessment. | docs/mqm-sage-findings.md and docs/mqm-sage-receipts.json |

## Limitations

- General-to-general inheritance is represented by a pinned reference, not executable expansion.
- MQM global-minimum initialization is unresolved beyond tested scopes.
- PHYS-PD may fail on encoded MQM constituents; scoped substitutes do not claim a PHYS-PD pass.
- ESPEI model forwarding and PhaseForgePlus equilibrium objective remain local patches; upstream merge status is unverified offline.
- uTDB is not parsed by pycalphad.
- The Bi-Na binary constitutive reduction is not established for arbitrary SUBG/SUBQ multicomponent models.
- The general MQM family is not registered; a separate fresh Bi-Na registration validates but cannot yet be planned for reproduction.
- All 150 observations are preserved, but exact cross-source repetition is unresolved and the covariance is a provisional modelling choice.
- Model domains and the two trace adjacent-phase fractions of 1.47e-8 remain qualifications; 28 solved states do not imply 28 identical phase lists.
- Saturated activity residuals use an approximate chemical-potential energy likelihood, not an exact Gaussian activity posterior.
- All 150 original ORC observation IDs recompute through SAGE. Existing state IDs remain unchanged and were not reissued.

## Citations

- Cao et al. (2014), CALPHAD 46, DOI 10.1016/j.calphad.2014.04.001
- ESPEI gradient update: https://github.com/PhasesResearchLab/ESPEI/pull/268
- PhaseForgePlus issue named by the preparation brief: https://github.com/dogusariturk/PhaseForgePlus/issues/168 (status unverified offline)
- Liu et al. (2013), DOI 10.1016/j.tca.2013.01.029
