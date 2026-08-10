# Verification Evidence

Date: 2026-08-10
Task: `CORE-WORKFLOW-STABILIZATION`

- `python3 -B -m pytest -p no:cacheprovider -q` — PASS, 95 tests.
- `ruff check` on changed Python files — PASS.
- `ruff format --check` on changed Python files — PASS after formatting.
- `python3 scripts/check_workflow.py check --project-root .` — PASS.
- Checks for `examples/minimal-t1` and `examples/full-t2` — PASS.
- `python3 scripts/bilingual_lint.py --strict .` — PASS, zero warnings.
- `python3 scripts/check_content_neutrality.py` — PASS, zero findings.
- `python3 scripts/adr-lint.py --project-root . --strict` — PASS.
- `git diff --check` — PASS.
- Negative regressions cover T3-to-T0/T1/T2 downgrade attempts, unassigned
  reviewer and committer actors, changed Manifest bindings, self-review,
  canonical record tampering, Manifest/index mismatch, and rename-source
  boundary bypasses.
