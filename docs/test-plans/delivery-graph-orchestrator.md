# Delivery Graph Orchestrator Test Plan

## Scope

Test configuration loading, record validation, identity separation, verdict
reduction, graph routing, loop protection, CLI behavior, and Skill structure.

## Critical Journeys

- A clean independent PASS advances to the next artifact.
- A routine finding returns REVISE.
- A material scope change returns ESCALATE.
- A blocked verdict and loop exhaustion stop safely.

## Unit Tests

Cover every public error code, required record field, verdict branch, unknown
change kind, reviewer independence, revision limit, non-progress fingerprint,
target-boundary violation, malformed Policy/Graph semantics, deterministic
input digests, current/successor authority, revision state invariants, and
terminal graph node.

## Integration Tests

Run the Skill CLI against temporary JSON records. Assert exit codes and stable
JSON for PASS, REVISE, ESCALATE, BLOCKED, COMPLETE, and malformed-input paths.

## Fixtures and Privacy

Construct synthetic records in temporary directories. Do not use real user
identities, prompts, project content, credentials, or absolute home paths.

## Failure Scenarios

Malformed JSON, missing/out-of-envelope targets, unknown node, artifact
mismatch, PASS with blocking findings, self-review including whitespace/case
variants, unknown protocol vocabulary, irreversible-action declaration drift,
unknown change kind, stale digest, and exhausted revisions must all fail closed.
Boolean revision/budget values and inconsistent revision/prior-digest pairs
must also fail closed; unauthorized reversible and human-required current nodes
must never advance.

Non-progress is evaluated before PASS/REVISE verdict reduction: an artifact at
revision greater than zero with equal current and prior digests must return
`E_LOOP` for either verdict and must not advance or complete.

Revision greater than the configured budget is malformed for every verdict.
At exactly the budget, PASS may converge while REVISE must return `E_LOOP`.

## Performance Boundary

Functional tests use small records. A focused benchmark may validate the Spec
budget but does not replace correctness tests. No network or subprocess other
than the local CLI is required.

## Acceptance Evidence

Preserve exact commands, exit codes, and sanitized summaries under the task
evidence directory. Full repository checks must pass before Candidate creation.

## Review and Commit Boundary

An independent reviewer evaluates the Candidate. Tests do not authorize commit
or later irreversible actions.
