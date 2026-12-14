# ADR-0004: Plan-Bound Authority and Recoverable Mutation

> **Status**: accepted
> **Date**: 2026-08-12
> **Decision makers**: human owner; independent technical reviewer

## Context

V4 installs and upgrades project files and may activate explicitly selected
host configuration. A command invocation, actor string, saved Plan, or prompt
confirmation is not durable authorization. Multi-file replacement also exposes
crash windows that can consume authority without producing truthful evidence or
leave a partially updated project.

## Options Considered

### Option A: Prompt immediately before each write

Ask the current terminal user for confirmation and then replace files. This is
simple but does not bind approval to exact content, cannot safely support CI,
and has weak crash/replay semantics.

### Option B: Mutable Grant with a consumed flag

Create an approval record and update it after use. This introduces races and an
ambiguous crash window between mutation and marking the Grant consumed.

### Option C: Immutable Plan/Grant, exclusive consumption, and WAL

Bind an immutable Grant to an exact deterministic Plan. Reserve it once through
exclusive create, persist an operation bundle and explicit WAL states, journal
every target, and close with a deterministic Receipt.

## Decision

Adopt Option C for every authorized operation, including read-only host probes.
Project mutation, host reads, and host activation use separately scoped Plans
and Grants.

## Rationale

Exclusive immutable consumption prevents replay without mutating approval
facts. The `CLAIMED → PREPARED → APPLYING → FINALIZING → APPLIED` sequence plus
`PENDING/DONE` target records makes every crash state detectable and
reconcilable. A deterministic Receipt makes finalization idempotent and keeps
the evidence truthful.

## Consequences

Positive:

- Authority is bound to exact targets, digests, operation, role, and time.
- Concurrent or repeated use of one Grant fails before unplanned work.
- Recovery can distinguish desired, preimage, and third-party content.
- Host observation and mutation have independent human-visible boundaries.

Negative:

- Even read-only authorized probes write local evidence and a Receipt.
- Adopted projects retain operation bundles, preimages, and consumption records.
- Implementations must handle fsync and exclusive-create behavior across
  supported filesystems.

Risks and mitigations:

- Crash between reservation and journal: `recover` reconstructs `CLAIMED` from
  the verified bundle; Doctor remains read-only and blocks other mutation.
- Crash after Lock promotion: idempotently create/verify the deterministic
  Receipt before marking `APPLIED`.
- A third party edits a target during recovery: stop mutation and expose exact
  backup, staged, and conflicting paths for manual restoration.

## References

- [V4 approved Spec §4.5, §5.5, §6.1, §8, §10](../specs/workflow-kit-v4.md)
- [V4 Impact Analysis §3, §7, §10](../impact/workflow-kit-v4.md)
- [V4 PRD US-2, US-5, US-6](../prd/workflow-kit-v4.md)
- Complements ADR-0002's immutable Candidate boundary.
