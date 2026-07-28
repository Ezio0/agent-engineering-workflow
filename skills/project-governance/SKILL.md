---
name: project-governance
description: Apply the platform-neutral Tier, approval, evidence, and irreversible-action boundaries defined by Agent Engineering Workflow.
author: Agent Engineering Workflow
version: 3.0.0
---

# Project Governance

Use this Skill when a task needs Tier selection, approval routing, Candidate
Review, commit boundaries, or T3 incident follow-up.

## Sources of Truth

1. `config/workflow-policy.json` — executable Tier and deadline data.
2. `.workflow/manifest.json` — current task, decision, and exact artifacts.
3. `docs/workflow/core-lifecycle.md` — universal lifecycle and roles.
4. `docs/platforms/<runtime>.md` — runtime mapping only.

Do not copy Tier thresholds or personal Profile permissions into this Skill.

## Procedure

1. Run `scripts/check_workflow.py classify --project-root <project>`.
2. Record the declared Tier and approval evidence in the Manifest.
3. Run `scripts/check_workflow.py check --project-root <project>`.
4. Implement only the declared Task ID and Target Files.
5. Generate a Candidate Package before commit.
6. Obtain an independent Review Decision when Policy requires it.
7. Let the Authorized committer perform the commit.
8. Verify and retain the Commit Receipt.
9. For T3, audit the incident record until required follow-up is complete.

## Authority Boundary

- Coordinator and worker roles do not imply commit authority.
- Approval is scoped to one Candidate ID.
- Commit approval does not imply push, merge, deploy, or cross-project writes.
- Runtime Profile names and local paths belong in environment configuration.

For Hermes, use `docs/platforms/hermes.md`. The mapping describes capabilities,
not a particular user's Profiles.
