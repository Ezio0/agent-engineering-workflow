# Sections Index

> **Status**: Active
> **Last reviewed**: 2026-07-12
> **Related**: [中文版](agent_engineering_workflow_sections_v1.0_2026-07-12.zh.md)

This is the top-level navigation index for the `agent-engineering-workflow` handbook. Each entry links to a section's `_index_en.md`.

## Workflow Stages (00–09)

| # | Section | Purpose | Status |
|---|---------|---------|--------|
| 00 | [Positioning](00-positioning/_index_en.md) | Who / why / underlying logic / what we are NOT | Active |
| 01 | [PRD](01-prd/_index_en.md) | Functional scope, user stories, acceptance | Active |
| 02 | [Spec](02-spec/_index_en.md) | API surface, data structures, error contracts | Active |
| 03 | [Plan](03-plan/_index_en.md) | Implementation steps, dependencies, risks | Active |
| 04 | [Test Plan](04-test-plan/_index_en.md) | Unit / Integration / E2E scope + coverage | Active |
| 05 | [Multi-Agent Coordination](05-multi-agent-coordination/_index_en.md) | 3-layer defense (Declaration + Isolation + Detection) for concurrent agents | Active |
| 06 | [Implementation](06-implementation/_index_en.md) | Single-task execution loop (Load → Code → Test → Commit → Report) | Active |
| 07 | [Review](07-review/_index_en.md) | Verify Task Report completeness + evidence (10 QG gate) | Active |
| 08 | [Commit](08-commit/_index_en.md) | Land approved work as git commit (Ezio-only authority, Conventional Commits format) | Active |

## Cross-Cutting Topics (10–19)

| # | Section | Applies to | Status |
|---|---------|-----------|--------|
| 10 | [Coding Practices](10-coding-practices/_index_en.md) | Code style: naming / types / errors / logging / comments / tests / deps / language idioms | Active |
| 11 | [Governance](11-governance/_index_en.md) | Roles × authority matrix; commit/push policy; profile boundaries; escalation | Active |
| 12 | [Pre-Execution Guard](12-pre-execution-guard/_index_en.md) | Tool-level enforcement: intercept unauthorized writes before they reach production | Active |

## Cross-Topic Indexes (90–99)

| # | Section | Purpose | Status |
|---|---------|---------|--------|
| 90 | [Pitfalls](90-pitfalls/_index_en.md) | Cross-topic pitfall index (43 entries across 6 categories) | Active |

## Top-Level Documents

| Document | Purpose | Status |
|----------|---------|--------|
| [Structure & Naming](agent_engineering_workflow_structure_and_naming_v1.0_2026-07-12.en.md) | Directory + filename convention | Active |
| [Sections Index](agent_engineering_workflow_sections_v1.0_2026-07-12.en.md) | This document | Active |
| [Initial PRD v1](01-prd/agent_engineering_workflow_prd_v1.0_2026-07-12.en.md) | PRD for this handbook project itself | v1.0 |
| [Initial Spec v1](02-spec/agent_engineering_workflow_spec_v1.0_2026-07-12.en.md) | Spec for this handbook project itself | v1.0 |

## Roadmap

The 9-stage workflow + cross-cutting topics are being filled in via discussion with Ezio, in this order:

1. **Positioning** (Stage 0) — first because most foundational
2. **PRD** (Stage 1) — depends on Positioning
3. **Spec** (Stage 2)
4. **Plan** (Stage 3)
5. **Test Plan** (Stage 4)
6. **Multi-Agent Coordination** (Stage 5) — hard prerequisite for Implementation (depends on Orchestrator integration)
7. **Implementation** (Stage 6)
8. **Review** (Stage 7)
9. **Commit** (Stage 8)
10. **Coding Practices** (Cross-Cutting 10)
11. **Governance** (Cross-Cutting 11)

After all sections are filled, the `global-launch-review` skill in Hermes will be updated to reflect the new 9-stage workflow.