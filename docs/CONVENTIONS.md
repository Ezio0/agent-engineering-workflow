# Project Conventions

## Purpose

This file is the entry point for repository structure, naming, and versioning
rules. Historical handbook documents predate these conventions and remain in
their existing numbered directories until an explicit migration is approved.

## Directory Structure

- Product requirements: `docs/prd/`
- Technical specifications: `docs/specs/`
- Impact analyses: `docs/impact/`
- Architecture decisions: `docs/adr/`
- Implementation plans: `docs/plans/`
- Test designs: `docs/test-plans/`
- Tests: `tests/unit/` and `tests/integration/`
- Reusable scripts: `scripts/`
- Runtime or example data: `data/`
- Historical handbook stages: existing numbered `docs/NN-*` directories

Do not add new feature documents to a numbered historical directory. New
feature documents use the directories above.

## Naming

- New documentation filenames use kebab-case.
- A feature uses the same basename across PRD, Spec, and Impact Analysis.
- A feature test design uses the same basename under `docs/test-plans/`.
- Engine and business-logic Python modules use snake_case.
- Unit tests use `tests/unit/test_<module>.py`.
- Integration tests use `tests/integration/test_<flow>.py`.
- User-specific names, profile identifiers, paths, preferences, thresholds,
  and environment values must not appear in universal workflow logic.

## Versioning

- Theory documents are immutable and receive a new `-vN` file when revised.
- Feature PRDs, Specs, and Impact Analyses are updated in place while their
  feature is active; Git history preserves revisions.
- Historical documents remain available but must be marked superseded when a
  new canonical document replaces them.

## Product Boundary

The repository defines a platform-neutral standards library. Platform-specific
sections explain how the same concepts map to Codex, Claude Code, Antigravity,
Qoder, or another registered coding tool.

Universal examples use role-based actors such as “product manager,”
“engineering lead,” “human owner,” “authorized committer,” “coordinator
agent,” and “worker agent.” They do not use real or fictional personal names.

Legal attribution in `LICENSE` and factual repository addresses are exempt
from this content-neutrality rule.
