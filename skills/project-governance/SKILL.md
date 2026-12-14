---
name: project-governance
description: Apply platform-neutral Tier selection, approval gates, worktree hygiene and irreversible-action boundaries during software delivery. Exclude ordinary questions and read-only investigations.
license: MIT
metadata:
  version: 4.0.0
  author: Agent Engineering Workflow
  tags: [governance, tier, workflow, approval]
  related_skills: [product-positioning, prd-authoring, spec-authoring, plan-authoring, test-plan-authoring, review-gate]
---

# Project Governance

Use this skill when a delivery task needs Tier selection, document gates,
independent review routing, worktree hygiene, or T3 incident follow-up. Skip it
for ordinary questions, read-only diagnosis, or standalone code review.

## Sources of Truth

1. Target project's `AGENTS.md` and `docs/CONVENTIONS.md` (project-specific rules).
2. `config/workflow-policy.json` — executable Tier, role and T3 deadline data.
3. `docs/workflow/core-lifecycle.md` — universal lifecycle and roles.
4. `docs/platforms/<tool>.md` — tool mapping for Codex, Claude Code, Antigravity
   or Qoder (loading skills, agents and hooks; never redefines workflow rules).

Do not copy Tier thresholds or local environment paths into this skill.

## Tier Selection and Delivery Flow

Choose the lightest Tier that fits the change; when unsure, pick the heavier
Tier or ask the human owner:

- **T0 (Direct)**: bounded config, copy or single-point maintenance that does
  not change interfaces or behavior → change → relevant verification.
- **T1 (Lean)**: clear bug fix, small feature, single-module refactor or
  dependency upgrade → one-page plan (`docs/plans/`) covering scope, acceptance
  criteria, critical journeys and test/review/commit boundaries → tests first →
  implementation → verification → independent review.
- **T2 (Full)**: new feature, cross-module/interface/schema change or migration
  → Positioning (if new product/direction) → PRD (human approval) → Spec with
  impact analysis & ADR if needed (human approval) → Plan & Test Plan → TDD
  implementation → full verification → independent review → Retro.
- **T3 (Emergency)**: production incident → structured incident record →
  focused fix and tests → independent approval → authorized commit →
  48-hour follow-up Retro/fix-forward.

Projects that track tasks with `.workflow/manifest.json` may also run
`scripts/check_workflow.py classify` and `check`; Candidate and Commit Receipt
subcommands (`candidate`, `review`, `receipt`) are optional evidence tools
(controlled by `commit_evidence` in Policy).

## Worktree and Concurrent-Agent Hygiene

- Use **one Git worktree per delivery task** so concurrent agents never collide
  on the index or working tree.
- Declare exact Target Files before coding and avoid touching files outside the
  task boundary.
- Before requesting commit authorization on a long-running branch, check for
  upstream divergence and rebase or resolve conflicts cleanly first.

## Authority Boundary

- Passing tests or an approved review never grants `git commit`, `git push`,
  `merge`, `deploy`, `release` or external communication authority.
- Never replace a required human gate with automated review unless the human
  owner explicitly approved doing so.
- Never bypass an approval gate by changing permission modes, flags or tools.
- Enforce the shared irreversible-command guard (`config/guard/irreversible-commands.json`
  + `scripts/guard_irreversible.py`) via each coding tool's hook or command policy.
- Reuse valid approval for the same scope and action; do not re-ask solely
  because a skill or conversation was reloaded.
- When a gate is missing, complete already-authorized preparation first, present
  a concrete reviewable result, and stop cleanly at the gate.
