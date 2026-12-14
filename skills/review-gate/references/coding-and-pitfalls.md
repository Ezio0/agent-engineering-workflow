# Coding Practices & Pitfalls Reference

Distilled from archived handbook stages `10-coding-practices` and `90-pitfalls`
(`docs/archive/handbook-v2/`). Check these during implementation and technical review.

## Coding Practices

1. **Data vs. logic separation**: keep engine code universal. User profiles,
   local paths, thresholds, weights and environment URLs belong in config/data.
2. **Explicit boundaries & types**: annotate public function signatures; avoid
   `Any` where a concrete shape is known; prefix internal helpers with `_`.
3. **Never swallow exceptions**: fail explicitly with context; do not catch
   `Exception` silently or return fake defaults on missing/invalid inputs.
4. **Minimal dependencies**: prefer standard library or existing project tools;
   do not introduce unreviewed packages.
5. **Reversible hygiene**: move obsolete code to `archive/` or `legacy/` rather
   than deleting it without trace.

## Recurring Pitfalls to Check in Review

- **Self-review masquerading as independent review**: the author or implementing
  session must not approve its own work when Policy requires independent review.
- **Summary over raw evidence**: inspect the actual diff and test outputs, not
  just the implementer's narrative summary.
- **Unbound or stale verification**: re-run affected tests after edits; green
  results from an earlier tree do not cover later changes.
- **Scope creep**: reject changes outside the declared Target Files or approved
  scope unless explicitly authorized.
- **Bypassing approval gates**: never switch permission modes, tools or flags to
  skip a required human decision.
- **Auto-deploying or pushing**: passing tests and review approval never grant
  `git commit`, `git push`, `merge`, `deploy` or external communication rights.
- **Worktree / stale-branch collision**: use one Git worktree per task; check
  upstream divergence before committing.
- **Placeholder tests**: tests must verify real behavior and failure paths, not
  string-match implementation prose to inflate counts.
