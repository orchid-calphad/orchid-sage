# Bi–Na protocol binding text for coordinator review

This is preparatory text for the requested next draft of bina-mqm-fit. It is not a registered or executable specific protocol. The server refused modify_protocol because the named repository draft is not a registered fresh assessment. No new assessment identifier, output hash, run card or fitted model is supplied here. The earlier specific protocol remains unchanged.

The intended dependencies are orchid-mqm-liquid-fit@0.2.0-draft and its pinned orchid-calphad-fit@2.3.0 reference. Their review copies do not establish a completed server migration.

## Objective and priors

Combine the MP and OQMD stability-margin evidence as one joint GLS observation, using source- and stratum-specific uncertainties and the measured correlation, paired count and subset from espei/dft/CALIBRATION.json, cross_source. Read these values; do not recompute or assume a correlation. Retain per-stratum correlations as sensitivities. No numeric calibration value is copied into this protocol text.

## Persistence constraints

Use each Kushwaha record only at its own observed temperature: BiNa lies within 100 J/mol-atom of the hull, so the margin is at least -100 J/mol-atom. Apply the approved within-tier hinge. These records report persistence and partial decomposition, not equilibrated competition. They do not justify a continuous domain, a hard nonnegative margin domain or the historical positive margin over 0–719 K.

## Series and duplicate accounting

Keep ORC-QYSC64K2CE, ORC-KWFFGC4AC3 and ORC-AFWGZ62NH7 in their own joint [43]+[44] series, retaining both Seith and Kubaschewski and Kubaschewski and Catterall citations. Use the approved schema-total covariance split, with the fitted fraction for the value type. Do not assign the rows to one original work. The requested treatment of the joint-series offset remains explicitly subject to the analytical-marginalization question in protocols/OPEN_QUESTIONS.md.

Retain ORC-AFWGZ62NH7 as a linked duplicate of ORC-QYSC64K2CE: the printed restatement equals twice the table value. Fit the measurement once, while retaining both records and their provenance. This establishes the duplicate relation, not an invented molar conversion or an uncertainty for an unsupported quantity.

## Exclusions, pending evidence and lineage

Apply exclusions according to the record's assemblage claim. Retain the historical diagram-assumed 100 J/mol-atom tier for inherited terms covered by that rule; records explicitly without an absence claim receive no exclusion. Keep excluded-phase hinges separate from current-model propagation of T and x measurement errors.

The Bi–Na v2 fit excludes pending Lim and Colbin plateau evidence. A later lineage version may use extracted phase-presence states and only equilibrium open-circuit voltages with established uncertainty. Retain source-disputed observations in the release but exclude them from fitting until resolved. Assumed background pressure preserves state identity. Continue with established evidence and list every open item or a representable sensitivity without filling gaps.

Preserve every model version and its evidence, protocol, code, environment and run-card pins. Report parameter, diagram, invariant and residual changes against the preceding version and identify the evidence that moved the fit. This protocol-editing task produces no fitted Bi–Na model.

## Provenance

Approved board decisions <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision>, <decision> and <decision>; protocol brief of 30 November 2026. Existing schema and protocol fields must be reused when the coordinator resolves the server registration.
