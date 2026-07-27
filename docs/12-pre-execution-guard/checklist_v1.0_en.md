# Pre-Execution Guard Checklist (v1.0)

> **Purpose**: Sign-off gate for configuring pre-execution guards before an agent starts work on a project.
> **How to use**: Fill this out when setting up guard configuration for a project. If any mandatory item is unchecked, **the guard is not ready**.
> **Related**: [中文版](checklist_v1.0_zh.md)

---

# Pre-Execution Guard Checklist: <Project Name>

> **Date**: YYYY-MM-DD
> **Reviewer**: <name>
> **Guard config**: <link to guard config file or plugin>

---

## Layer 1: Resource Guard (mandatory)

Each item must be ✅.

- [ ] **Protected path list defined**: all production database files, production config files, production code checkouts, and secret files are identified and documented.
- [ ] **File write tools intercepted**: `write_file`, `patch`, `edit` (or framework equivalents) check target paths against the protected list.
- [ ] **Terminal intercepted**: shell commands referencing protected paths (via `grep`, `sed`, `cat >`, `python -c`, etc.) are caught.
- [ ] **Bypass detection configured**: writing a script to a temporary location and executing it against a protected resource is intercepted at the terminal layer.
- [ ] **Action decided per path**: each protected path has a documented `block` or `approve` decision.
- [ ] **Block message is actionable**: the message returned to the LLM explains what was blocked and what to do instead (e.g., "request human authorization").

## Layer 2: Workflow State Guard (recommended for T2+)

- [ ] **State file configured**: `agent_state.json` (or equivalent) tracks gate transitions.
- [ ] **Gates mapped**: each workflow gate (docs loaded, PRD approved, spec approved, tests passing, staging verified) has a corresponding state key.
- [ ] **State update mechanism**: the workflow updates the state file when a gate is passed.
- [ ] **Stale state handling**: a mechanism exists to reset or override stale state (e.g., manual `--reset-state` flag).

## Layer 3: Environment Isolation (recommended)

- [ ] **Worktree default**: agents work in a git worktree, not in the main checkout.
- [ ] **Production paths outside worktree root**: verified that production resources are not reachable from the worktree.
- [ ] **Cleanup procedure**: worktree removal and branch deletion after merge is documented.

## Verification (mandatory)

- [ ] **Guard tested**: attempted a protected write in a test session and confirmed it was intercepted.
- [ ] **Legitimate work unblocked**: verified that normal development operations (writing to non-protected paths) are not affected.
- [ ] **Bypass attempt tested**: attempted the indirect path (write script → execute) and confirmed it was caught.
- [ ] **CI integration**: guard test is included in CI (if CI exists for the project).
