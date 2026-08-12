# Project Agent Instructions

## Scope

These instructions apply to the entire repository. Read `docs/CONVENTIONS.md`
before creating or moving files. The platform-neutral lifecycle is defined by
`docs/workflow/core-lifecycle.md`; executable requirements live only in
`config/workflow-policy.json` and `config/delivery-graph.json`.

## Start Every Delivery Task

1. Use one Git worktree and one active `.workflow/manifest.json` per task.
2. Run `python3 scripts/check_workflow.py classify --project-root .` before
   implementation and record the decision in the Manifest.
3. Keep `target_files` exact and project-relative. Do not add unrelated files.
4. Complete the documentation required by the selected Tier before coding.
5. Keep user-specific and environment-specific values out of engine logic;
   place thresholds and policy values in configuration.

## Tier and Documentation Gates

- T0: bounded maintenance with a registered change and explicit test, review,
  and commit boundaries.
- T1: create a Lean Scope containing Scope, Acceptance Criteria, Critical
  Journeys, Test Boundary, Review Boundary, and Commit Boundary.
- T2: complete Positioning, PRD, Spec, Impact Analysis, Plan, and Test Plan.
  After the human owner approves one Authority Envelope, use
  `orchestrate-delivery-graph` to obtain deterministic validation and an
  independent artifact-review PASS at each routine transition. Return to the
  human only for policy-defined material choices, authority expansion,
  reviewer conflict, non-convergence, or irreversible actions.
- T3: begin with a structured incident record and retain passing test evidence,
  independent approval, and deadline-bound follow-up records.

Use an ADR only for an architecture decision and update the roadmap only for a
product-direction change. For hotfixes, tests and impact analysis remain
mandatory. For configuration or copy changes, implementation may proceed
directly, but relevant tests and workflow checks are still required.

## Review and Authority Boundaries

- Artifact quality approval and human authority are separate. A valid automated
  artifact review permits only the configured next reversible node.
- For T1-T3, the author or implementing task cannot act as its independent
  artifact or Technical reviewer.
- Before commit, stage only Manifest targets, retain sanitized test evidence,
  and generate a Candidate with `scripts/check_workflow.py candidate`.
- Candidate approval covers only the exact staged tree and does not authorize
  commit, push, merge, deployment, release, or external messages.
- Commit and all later irreversible actions require the authority explicitly
  granted by the user and the active Manifest.
- Never deploy automatically. Stop for explicit deployment authorization.

## Required Verification

Run checks appropriate to the change, including at minimum:

```bash
python3 scripts/check_workflow.py check --project-root .
python3 -B -m pytest -p no:cacheprovider -q
python3 scripts/bilingual_lint.py --strict .
python3 scripts/check_content_neutrality.py
git diff --check
```

Run the T1 and T2 example checks when changing workflow policy, validation,
evidence handling, CLI behavior, or project instructions. A green test run does
not replace independent Review or Receipt verification.
