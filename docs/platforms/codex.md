# Codex Platform Mapping

Codex acts as a coordinator or worker according to the active task. Local file
editing and test execution map to implementation; an explicit user instruction
or configured approval maps to an irreversible action boundary.

Use the same Manifest, Candidate ID, Review Decision, and Commit Receipt as the
core lifecycle. A Codex thread that implemented the Candidate must not be
treated as the independent Technical reviewer when separation is required.

## Project Instructions

Use a tracked `AGENTS.md` at the workspace root for universal workflow rules and
the nearest project or module `AGENTS.md` for local commands, architecture, and
gotchas. Tool-specific legacy files may be migrated only after their useful
project knowledge is preserved in `AGENTS.md`.

## Task Isolation and Actors

- Use one Git worktree and one active Manifest per delivery task.
- Record a stable, non-secret actor identifier for the implementing Codex task.
- Use a separately assigned Codex task or a human Technical reviewer for
  independent Review; do not relabel the implementing task as the reviewer.
- Reviewer actor identity must match the Manifest assignment; identity, role,
  outcome, Manifest hash, and Review ID are retained as detached evidence.

## Authority Mapping

- File edits and tests do not imply commit authority.
- Candidate approval authorizes only the exact staged tree.
- Commit authority does not imply push, merge, deployment, release, message
  sending, or cross-project changes.
- Codex should stop and request direction whenever the next action crosses one
  of those boundaries without explicit authorization.

## CLI Mapping

Run `check_workflow.py classify` before implementation, maintain exact
`target_files` in the active Manifest, run `check` before handoff, and use the
`candidate`, `review`, and `receipt` commands for the corresponding state
transitions. Codex does not treat a green test run as a substitute for the
independent Review or Receipt.

The CLI validates actor-ID claims against the Manifest but does not authenticate
the operating-system or Codex caller. Use a trusted platform approval or CI
identity boundary when proof of the human or agent identity is required.
