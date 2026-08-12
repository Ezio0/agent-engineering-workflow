# Delivery Graph Orchestrator — Technical Specification

> Status: Approved design direction on 2026-08-12.
> PRD: `docs/prd/delivery-graph-orchestrator.md`

## §1 Overview

Implement a thin orchestration Skill over a configuration-driven reducer. The
Skill coordinates author and reviewer agents; deterministic Python validates
records and chooses a legal transition.

## §2 Goals

- Make routine artifact gates autonomous and auditable.
- Keep material product decisions and irreversible actions human-controlled.
- Produce identical decisions for identical records and configuration.
- Fit the existing Manifest, Tier, Candidate, Review, and commit boundaries.

## §3 Non-Goals

- No daemon, database, queue, or network dependency.
- No generic graph execution platform.
- No mutation of artifacts by the validator.
- No replacement for Candidate review or commit authorization.

## §4 Architecture

```mermaid
flowchart LR
  E[Authority Envelope] --> A[Author Agent]
  A --> V[Deterministic Validator]
  V --> R[Independent Reviewer]
  R --> D[Verdict Reducer]
  D -->|REVISE| A
  D -->|PASS| N[Next Graph Node]
  D -->|ESCALATE| H[Human Exception Gate]
  D -->|BLOCKED| B[Preserved Blocked State]
```

`config/delivery-graph.json` owns nodes and transitions.
`config/workflow-policy.json` owns review rules, loop limits, and material
change categories. `core/artifact_review.py` contains only universal parsing,
validation, and reduction logic. The Skill explains how to assemble the inputs
and use the decision. Every Graph node declares `terminal` and
`human_authority_required`; validation cross-checks irreversible actions in
Policy against those node flags so a missing declaration cannot relax safety.

## §5 Data Model

Authority Envelope fields: `schema_version`, `task_id`, `goal`, `non_goals`,
`allowed_targets`, `allowed_change_kinds`, `human_required_change_kinds`, and
`authorized_actions`.

State fields: `schema_version`, `task_id`, `node`, `artifact`, `author_id`,
`reviewer_id`, non-empty project-relative `targets`, `revision`,
`artifact_digest`, `previous_artifact_digest`, and `open_finding_ids`. State
targets must be a subset of the Authority Envelope target allowlist.

Verdict fields: `schema_version`, `verdict`, `artifact`, `scope_changed`,
`change_kinds`, and `findings`. A finding has `id`, `severity`, `evidence`,
`required_change`, `verification`, and `status`.

Decision fields include `task_id`, `artifact`, `current_node`, input verdict,
decision/code/message, successor, revision, human-required flag, and canonical
SHA-256 digests for the Envelope, State, and Verdict inputs. Digests bind the
decision without storing prompt or artifact bodies.

## §6 API Surface

Library API:

```python
load_delivery_graph(path) -> dict
validate_bundle(envelope, state, verdict, graph, artifact_review_policy) -> None
reduce_verdict(envelope, state, verdict, graph, artifact_review_policy) -> dict
```

Skill CLI:

```text
validate_artifact_bundle.py --envelope FILE --state FILE --verdict FILE
                            [--graph FILE] [--policy FILE] [--format text|json]
```

Exit `0` means a valid decision; exit `1` means a valid non-passing decision;
exit `2` means malformed input or configuration.

## §7 Error Model

- `E_INPUT`: malformed JSON or missing required field.
- `E_GRAPH`: unknown node, transition, terminal semantics, safety-policy
  mismatch, or artifact mismatch.
- `E_INDEPENDENCE`: identities are non-canonical or author and reviewer match
  after whitespace/case normalization.
- `E_FINDINGS`: PASS contains blocking or unresolved findings.
- `E_SCOPE`: change kind or reviewed target exceeds the Authority Envelope.
- `E_AUTHORITY`: the current or successor node action lacks Envelope authority,
  or the node is explicitly human-authority-required.
- `E_LOOP`: revision budget exhausted or digest shows no progress.
- `E_BLOCKED`: reviewer explicitly blocks the artifact.

Errors are stable codes with concise messages. Unknown state fails closed.

## §8 Failure Modes

- Missing envelope: stop; never infer authority from chat or a saved plan.
- Missing, absolute, escaping, or out-of-envelope target: fail closed.
- Non-canonical identity or reviewer equal to author after case-folding: return
  `E_INDEPENDENCE`.
- Unsupported verdict/status/severity vocabulary: return `E_INPUT`.
- Graph/Policy irreversible-action disagreement: return `E_GRAPH`.
- PASS with open findings: return `E_FINDINGS`.
- Unknown change category: treat it as human-required and return `E_SCOPE`.
- Revision reaches policy limit: return `E_LOOP` and preserve findings.
- Current and previous digests match on a revised artifact with PASS or REVISE:
  return `E_LOOP` before any passing transition.
- Revision must be a non-boolean integer; revision zero requires no prior
  digest, while every later revision requires one.
- Revision greater than the configured budget is an invalid state for every
  verdict. Revision equal to the budget may still PASS and converge, but another
  REVISE returns `E_LOOP`.
- The current node action is checked before reduction; a human-required current
  node or an action absent from the Envelope returns `E_AUTHORITY`.
- Unknown graph successor: return `E_GRAPH`.
- PASS on the final reversible node: return `COMPLETE` directly; never require
  a synthetic `none` permission or review of the terminal marker.

## §9 Performance Budget

For records below 1 MiB and graphs below 100 nodes, validation p95 is under
100 ms on the repository CI class, peak RSS is below 64 MiB, and network usage
is zero. The budget excludes agent authoring and review latency.

## §10 Security and Privacy

The reducer trusts no actor string as authentication; identities are evidence
claims supplied by the runtime. It enforces separation but delegates identity
proof to the platform. Records must not include prompts, credentials, artifact
bodies, or absolute home paths. Authorized actions are an allowlist; absence
means denial.

## §11 Open Questions

None block this implementation. Platform-specific identity attestation and a
persistent executor remain explicit future work outside this Skill.

## §12 References

- `docs/prd/delivery-graph-orchestrator.md`
- `docs/adr/0006-artifact-review-authority-separation.md`
- `config/workflow-policy.json`
- `docs/workflow/core-lifecycle.md`
