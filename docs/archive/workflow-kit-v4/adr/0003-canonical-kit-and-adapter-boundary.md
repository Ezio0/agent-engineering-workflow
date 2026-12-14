# ADR-0003: Canonical Kit Compilation and Declarative Adapter Boundary

> **Status**: accepted
> **Date**: 2026-08-12
> **Decision makers**: human owner; independent technical reviewer

## Context

V4 must ship one workflow product for Codex, Hermes, and OpenClaw without
creating three drifting workflow implementations. The repository currently has
machine-readable lifecycle Policy plus overlapping handbook pages, Skills, and
platform explanations. A durable authority boundary is required before adding
Graph routing, packaging, and project adoption.

## Options Considered

### Option A: Keep the handbook as the primary source

Generate packages by selecting and copying documentation and Skills. This is
familiar but leaves behavior implicit and mechanically unverifiable.

### Option B: Maintain one native source tree per platform

Give Codex, Hermes, and OpenClaw independent Skills, templates, and rules. This
fits each runtime closely but duplicates Tier, gate, evidence, and authority
semantics and makes equivalence unprovable.

### Option C: Compile declarative canonical sources through thin adapters

Use Policy, Graph, Catalog, schemas, canonical thin Skills, and templates as
authority. Bind them with a Kit Manifest. Platform descriptors declare only
discovery, precedence, activation, invocation, compatibility, and degradation.

## Decision

Adopt Option C. Canonical machine-readable sources are authoritative; Skills,
platform adapters, project installations, documentation, and packages are
validated projections.

## Rationale

This model gives all three current platforms identical lifecycle semantics,
allows deterministic generation and coverage validation, and keeps platform
differences in data rather than engine branches. It also makes the product
installable without turning generated output or historical handbook content
into a competing source of truth.

## Consequences

Positive:

- One change can be validated against every platform.
- Catalog and Graph coverage become mechanically testable.
- Third-party adapters can implement a stable declarative contract.
- Generated drift and active historical references fail closed.

Negative:

- Canonical schemas and compatibility rules require disciplined versioning.
- Platform-native features may need explicit `mapped`, `human_required`, or
  `unsupported` states instead of ad hoc specialization.
- Existing long Skills and handbook links require migration and archive work.

Risks and mitigations:

- A descriptor may misstate runtime behavior: require native runtime probes,
  effective-origin checks, conformance fixtures, and minimum-version gates.
- Canonical sources may still drift: bind every component by version and digest
  in `workflow-kit.json`; reject generated inputs.

## References

- [V4 approved Spec §4–§6](../specs/workflow-kit-v4.md)
- [V4 Impact Analysis §2–§5](../impact/workflow-kit-v4.md)
- [V4 PRD US-3, US-4, US-7, US-8](../prd/workflow-kit-v4.md)
- Preserves ADR-0001; does not supersede it.
