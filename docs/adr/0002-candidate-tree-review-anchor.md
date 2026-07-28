# ADR-0002: Candidate Tree as the Pre-Commit Review Anchor

> Status: accepted
> Date: 2026-07-27
> Decision owner: Project maintainers

## Context

The active workflow says the Task Report is produced after commit, Review
requires a real commit SHA, and Commit requires an approved Review Decision.
All three requirements cannot be true in one acyclic process.

The review anchor must exist before commit, be immutable, and let the final
commit prove that it contains exactly the approved content.

## Options Considered

### Option A: Commit first, then review

This preserves the current SHA-based evidence but violates the stated
review-before-commit boundary. Reverting a rejected commit is not equivalent to
preventing it.

### Option B: Review an ordinary patch file

A SHA-256 patch digest is portable and simple, but patch application can depend
on base state and does not directly prove the final commit tree.

### Option C: Review a staged Git tree plus hashed evidence

The candidate records the base commit, staged tree object ID, full-index binary
patch hash, target files, and test-evidence hashes. The final commit can be
verified by comparing its parent and tree.

### Option D: Create a temporary commit and rewrite/reset after review

This provides a SHA but introduces history mutation, confusing audit semantics,
and destructive recovery paths.

## Decision

Adopt Option C: review an immutable staged candidate tree, then verify the
authorized commit and emit a detached Commit Receipt.

## Rationale

- Git tree equality proves the committed content matches the approved content.
- The base commit prevents a candidate from silently moving to another parent.
- SHA-256 evidence hashes are independent of the repository's Git object
  format.
- The workflow does not need a commit before approval.
- A detached receipt avoids the impossible requirement for a commit to contain
  a file naming its own final SHA.

## Consequences

Positive:

- Stage 6–8 becomes an acyclic, verifiable state machine.
- Any post-review content change invalidates the approval.
- The authorized committer remains outside the engine.
- Evidence can map to local, Hermes, code-hosting, or CI storage.

Negative:

- Candidate creation requires Git and a prepared index.
- Detached evidence needs an explicit retention/export strategy.
- Merge commits and rebases require a new candidate rather than reusing an
  approval.

Risks and mitigations:

- The index may contain unrelated files. Candidate creation checks the declared
  target-file boundary.
- Local evidence may be lost with `.git`. CI uploads it, and platform mappings
  define durable sinks.
- A reviewer may approve stale content. Review Decision records the candidate
  ID, and receipt verification rejects all mismatches.
- Git object formats differ. The candidate records the format and treats Git
  object IDs separately from SHA-256 evidence digests.

## References

- Spec §4.6–4.8: `docs/specs/core-workflow-stabilization.md`
- PRD US-2 and FR-2: `docs/prd/core-workflow-stabilization.md`
- Related ADR: `docs/adr/0001-manifest-driven-workflow-validation.md`

## Approval

Status: Accepted at the Design Gate on 2026-07-27.
