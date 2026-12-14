# Project Agent Instructions

## Scope

These instructions apply to the entire repository. Read `docs/CONVENTIONS.md`
before creating or moving files. The platform-neutral lifecycle is defined by
`docs/workflow/core-lifecycle.md`; executable Tier and deadline rules live in
`config/workflow-policy.json`.

## Start Every Delivery Task

1. Use one Git worktree per delivery task.
2. Choose the lightest Tier that fits the change (or run
   `python3 scripts/check_workflow.py classify --project-root .` when using a
   Manifest).
3. Keep `target_files` exact and project-relative. Do not add unrelated files.
4. Complete the documentation required by the selected Tier before coding.
5. Keep user-specific and environment-specific values out of engine logic;
   place thresholds, tool paths, and guard patterns in configuration.
6. Maintain bilingual (EN/ZH) documentation pairs for active documentation.

## Tier and Documentation Gates

- T0: bounded maintenance with explicit test, review, and commit boundaries.
- T1: one-page plan (`docs/plans/`) covering Scope, Acceptance Criteria,
  Critical Journeys, Test Boundary, Review Boundary, and Commit Boundary.
- T2: Positioning (when needed), PRD, Spec (including Impact Analysis and ADR
  when needed), Plan, and Test Plan. Human confirmation gates cannot be replaced
  by automated review without explicit human owner approval.
- T3: begin with a structured incident record and retain passing test evidence,
  independent approval, and deadline-bound follow-up records.

## Review and Authority Boundaries

- For T1–T3, the author or implementing task cannot act as its independent
  Technical reviewer.
- Candidate and Commit Receipt (`scripts/check_workflow.py candidate|review|receipt`)
  are optional under Policy 4.0.0; projects that adopt them bind review to the
  exact staged tree.
- Passing tests and review approval never grant commit, push, merge,
  deployment, release, or external-message authority.
- Never deploy automatically. Stop for explicit authorization.

## Required Verification

Run checks appropriate to the change, including at minimum:

```bash
python3 -B -m pytest -p no:cacheprovider -q
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
python3 scripts/check_workflow.py check --project-root .
python3 scripts/bilingual_lint.py --strict .
python3 scripts/check_content_neutrality.py
git diff --check
```

A green test run does not replace independent review or explicit commit
authorization.
