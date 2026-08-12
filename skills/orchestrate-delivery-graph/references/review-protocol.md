# Artifact Review Protocol

## Records

Store task-local records below `.workflow/delivery/<task-id>/`. Bind records by
`task_id`, artifact name, graph node, actor identities, revision, and artifact
digest. Do not store prompts or artifact bodies in review records.

An Authority Envelope contains:

```json
{
  "schema_version": "1.0",
  "task_id": "TASK-ID",
  "goal": "Bounded outcome",
  "non_goals": ["Explicit exclusion"],
  "allowed_targets": ["project/relative/path"],
  "allowed_change_kinds": ["clarification", "traceability", "testability"],
  "human_required_change_kinds": ["goal", "non-goal", "target-boundary"],
  "authorized_actions": ["documentation", "implementation", "verification"]
}
```

Artifact state contains `schema_version`, `task_id`, `node`, `artifact`,
`author_id`, `reviewer_id`, non-empty project-relative `targets`, `revision`,
`artifact_digest`, `previous_artifact_digest`, and `open_finding_ids`. Every
state target must be listed in the Authority Envelope. Absolute paths,
backslashes, `.`/`..` segments, duplicates, and an empty target set fail closed.
Revision is a non-boolean integer. Revision zero requires a null prior digest;
every later revision requires a non-empty prior digest.
Revision greater than the configured budget is invalid. At the budget boundary,
PASS may converge but REVISE escalates with `E_LOOP`.

## Reviewer Assignment

Create a fresh independent review task when the runtime supports it. Give it
only the raw artifact bundle and this instruction:

```text
Review the named artifact against its upstream sources, Authority Envelope,
repository contract, and acceptance criteria. Return exactly one structured
verdict. Do not edit files and do not infer authority.
```

Do not disclose the expected result or ask the reviewer to confirm the author's
conclusion. Actor IDs are canonical identifiers: surrounding whitespace is
invalid, and independence comparisons are case-insensitive. A cosmetic actor-ID
variant cannot make self-review independent.

## Verdict

Use:

```json
{
  "schema_version": "1.0",
  "verdict": "PASS",
  "artifact": "prd",
  "scope_changed": false,
  "change_kinds": [],
  "findings": []
}
```

Each finding contains `id`, `severity`, `evidence`, `required_change`,
`verification`, and `status`. Use only policy-defined severities and statuses.
Keep `evidence` factual and point to a section, requirement, command result, or
digest. Make `required_change` actionable and `verification` mechanically
checkable.

## Verdict Meaning

- `PASS`: no open finding remains and no authority boundary changed.
- `REVISE`: all required changes are routine and inside the envelope.
- `ESCALATE`: at least one material choice or authority expansion is required.
- `BLOCKED`: progress is impossible until an external condition changes.

Never issue a conditional PASS. Use `REVISE` for any unresolved issue.

The reducer decision records the current node, input verdict, and canonical
SHA-256 digests of the Envelope, State, and Verdict. These fields bind the
decision to its exact inputs without copying document bodies into the record.

## Reduction and Loop Rules

Run the bundled validator for every verdict. Preserve the input records and
returned decision. For `REVISE`, keep finding IDs, increment revision, record
the prior digest, change the artifact, and use a new independent review. Stop
when the configured budget is exhausted or a revision makes no digest progress.
Apply the no-progress check before both PASS and REVISE transitions so a new
reviewer verdict cannot advance an unchanged revised artifact.

The reducer verifies both the current and successor node actions against the
Authority Envelope. A current node marked `human_authority_required` is not an
artifact-review node and returns `E_AUTHORITY`; artifact PASS cannot stand in
for the separate human authorization and execution record.

If two valid independent reviews disagree on a blocking result, record
`reviewer-conflict` and escalate. Do not resolve the conflict by majority vote
or by asking the author to choose.

A PASS from the final reversible node returns `COMPLETE` directly when its
successor is the terminal marker. The terminal marker is lifecycle state, not a
synthetic artifact that needs review or an action named `none`.
