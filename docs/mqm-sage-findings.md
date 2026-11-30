# SAGE findings from MQM registration

The MCP continuation registered a retrospective Bi–Na assessment and its 15 historical run cards. The server's fresh draft is `bina-mqm-fit@0.3.0`, based on `orchid-calphad-fit@2.1.2` with two specific MQM steps added through `modify_protocol`. It is distinct from the branch draft that instantiates `orchid-mqm-liquid-fit@0.1.0-draft`. Agent interpretations remain labelled as such, including the server warning on the established-practice decision. Neither draft is PI-approved or independently reproduced.

| Operation | Observed response | Consequence |
|---|---|---|
| Required protocol reads | Successful | The base, Bayesian draft and approved Cr–Ni example were read through MCP. |
| `propose_general_change`, `change.type=create_family` | Refused; exact response below | The new general family remains on the branch. |
| `new_assessment` | Draft created | Fresh registration defaults to a TDB and the base one-shot workflow. |
| Offline `gather_evidence` | Six invariant datasets, nine states, ten IDs; experimental export directory absent | This bundle does not reproduce the historical 150-record objective. |
| `record_decision` | Four responses recorded; agent warning retained | Source judgements are interpretations, not PI approvals. |
| `modify_protocol` | Two additions accepted | `local_mqm` and `global_mqm` support historical registration only. |
| `record_external_run` | 15 cards accepted | Nine local/compound cards and six global cards are preserved. |
| `compute_ids` | All 150 original ORC IDs match | No observation or state ID was replaced. |
| `validate` | Zero errors; 21 valid cards including six evidence-builder cards | One pending artifact hash remains explicit. |
| `verify_inputs` | 38 matching references, no mismatch or missing file, one unhashed artifact | This is not recursive verification of the full historical input set. |
| `plan_reproduction` | Unknown protocol for both the fresh id and its path | No executable reproduction plan was returned. |

The exact response to the create-family probe was:

```text
refused: change.type must be one of ['add_parameter', 'add_step', 'parameter_default', 'remove_step', 'step_command', 'step_kind', 'step_text']
```

The server needs a create-family operation, or an equivalent validated import, that accepts a new identity, initial version and schema-valid general document, checks its referenced base protocol, records who proposed it and why, and writes only to server state. It must preserve the base family and distinguish proposal from approval. This is a capability proposal, not a new scientific schema field; existing protocol fields already represent the MQM document.

Fresh reproduction needs to resolve the registry entry and its current version throughout planning. Supplying the fresh id fails on `bina-mqm-fit`; supplying the current JSON path reaches an internal lookup and fails on `bina-mqm-fit@0.3.0`. Source inspection confirms that planning uses the repository protocol resolver, including an internal id lookup. A supported plan must also report missing executable bindings and the native DAT artifact instead of implying a packaged TDB replay. No direct state edit, resolver patch or copied repository registration was used here.

The artifact and evidence interfaces need corresponding documented operations. Fresh creation hardcodes a TDB placeholder, and the exposed change types cannot replace the artifact object or import the complete pinned historical overlay as an input bundle. The gathered ZPF states have no registry state IDs, and their generated exclusions do not preserve the historical per-observation tiers and diagram assumptions. Those results remain evidence of current tool behavior. They were not substituted for the source records, saturated activities or their chemical-potential constraints.

The exact requests and full responses are retained locally, with SHA-256 commitments in `mqm-sage-receipts.json`. Raw responses include local paths and remain outside this public copy. Initial access denials, the rejected restricted run-root location, the first bundle with a phase-name transcription error, and its corrected successor are retained. The selected model, source observations, original state IDs and historical search limitations are unchanged.
