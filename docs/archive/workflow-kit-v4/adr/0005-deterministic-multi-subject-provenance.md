# ADR-0005: Deterministic Multi-Subject Release Provenance

> **Status**: accepted
> **Date**: 2026-08-12
> **Decision makers**: human owner; independent technical reviewer

## Context

V4 must generate official packages for three adapters from one reviewed source
tree. Conformance must test the exact payload that will be sealed, provenance
must cover all platform subjects, and no record may hash itself or a downstream
archive. Official status also requires publisher trust beyond internal
checksums.

## Options Considered

### Option A: Build the ZIP first and embed its digest in provenance

This appears direct but embedding provenance changes the ZIP and therefore its
digest, creating a circular dependency.

### Option B: Reuse one payload provenance claim for all adapters

This simplifies the release command but cannot prove which Codex, Hermes, and
OpenClaw payload/report pairs were tested.

### Option C: Ordered multi-subject provenance before archive sealing

Assemble deterministic payloads, run conformance against each payload digest,
create one provenance statement with a sorted subject per adapter, sign it
detached, then seal archives and emit detached archive checksums.

## Decision

Adopt Option C. `PackageSetRequest` is the explicit cardinality contract for
single- or three-adapter provenance and sealing.

## Rationale

The ordered graph is acyclic, reproducible, and precise about what was tested.
It supports one atomic three-platform release Gate without pretending that
different adapter payloads share one digest. Detached signatures establish
configured publisher trust without making signature bytes self-referential.

## Consequences

Positive:

- Every package maps to one adapter, one payload digest, and its reports.
- `package seal --all` can reject missing, duplicate, stale, or mismatched
  subjects before producing partial official output.
- Repeated builds can prove byte-for-byte deterministic payload/archive output.
- Local-untrusted and official artifacts have explicit, verifiable trust classes.

Negative:

- Packaging is a staged workflow rather than one opaque command.
- The release retains payload manifests, reports, provenance, signatures, and
  detached archive checksums as separate artifacts.
- External signer/verifier latency needs explicit timeout handling.

Risks and mitigations:

- Partial signature parameters could create ambiguous trust: signature and
  trust root are a required pair or both absent.
- One platform could silently lag: `--all` requires exactly Codex, Hermes, and
  OpenClaw subjects and blocks the whole result on any failure.
- Archive tools may vary: normalize paths, timestamps, modes, line endings,
  member order, and compression settings through the Kit Manifest.

## References

- [V4 approved Spec §5.5–§5.6 and §6.4](../specs/workflow-kit-v4.md)
- [V4 Impact Analysis §3.3, §7, §8](../impact/workflow-kit-v4.md)
- [V4 PRD US-7 and US-8](../prd/workflow-kit-v4.md)
- Preserves ADR-0002's reviewed-tree provenance input.
