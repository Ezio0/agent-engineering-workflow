# Hermes Platform Mapping

> Maps Hermes capabilities to the platform-neutral core lifecycle.
> This document contains no user-specific Profile names or permissions.

## Role Mapping

| Core role | Hermes mapping |
|---|---|
| Human owner | The human participant who gives explicit approval in the active session |
| Product reviewer | A human or separately assigned review session |
| Technical reviewer | A review session that did not produce the Candidate |
| Authorized committer | A human or coordinator Profile explicitly authorized for this commit |
| Coordinator agent | The Hermes Profile/session responsible for routing and evidence assembly |
| Worker agent | A bounded worker session or delegated subtask |

Profile identifiers and filesystem locations belong in local configuration,
not this mapping.

## Standard Flow

1. The coordinator loads `.workflow/manifest.json` and the selected Policy.
2. Worker sessions receive one Task ID, Target Files, acceptance criteria, and
   test boundary.
3. Workers return patches or stage changes in an isolated worktree.
4. The coordinator generates the Candidate Package.
5. An independent reviewer records a detached Review Decision.
6. The authorized committer commits only the approved Candidate.
7. The coordinator generates and retains the Commit Receipt.

## Approval Boundary

Hermes must treat approval as scoped data:

- approval belongs to one Candidate ID
- silence is not approval
- prior approval is not approval for a changed Candidate
- commit approval is not push, merge, or deploy approval

Whether a specific Profile can commit is an environment configuration decision.
The universal workflow only requires the role and evidence.

## Evidence Storage

Local default: `.git/workflow-evidence/`.

Teams may export Candidate, Review Decision, and Commit Receipt records to a
task system or durable artifact store. Exports must preserve Candidate ID and
must not include secrets or private absolute paths.

## Multi-Agent Work

Use declaration, isolation, and detection:

- declare Task ID and Target Files before delegation
- isolate write-capable workers by worktree or equivalent boundary
- detect overlap before applying or staging patches

Worker agents never gain additional authority merely because their task is
small or urgent.
