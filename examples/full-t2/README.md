# Executable T2 Example

This fixture models a small release-notes checker using the complete T2
documentation lane. All actors are expressed as project roles.

## Structure

```text
full-t2/
├── .workflow/manifest.json
└── docs/
    ├── 00-positioning/release-notes-checker.md
    ├── 01-prd/release-notes-checker.md
    ├── 02-spec/release-notes-checker.md
    ├── 03-plan/release-notes-checker.md
    └── 04-test-plan/release-notes-checker.md
```

## Validation

From the repository root:

```bash
python3 scripts/check_workflow.py check \
  --project-root examples/full-t2
```

Expected result: `PASS`.

This example is intentionally compact, but it uses the same Policy, Manifest,
validator, and CI path as a real project.
