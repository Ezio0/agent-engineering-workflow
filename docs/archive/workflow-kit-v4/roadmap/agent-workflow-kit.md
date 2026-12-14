# Agent Engineering Workflow Kit Positioning and Roadmap

> **Status**: Product requirements and technical design approved
> **Date**: 2026-08-11
> **Supersedes for V4 product direction**:
> `docs/00-positioning/agent_engineering_workflow_positioning_v1.0_2026-07-15.zh.md`
> **Decision evidence**: Human owner confirmed that the repository must become
> a product rather than remain primarily a handbook.

## WHO

### Existing users

Experienced individual developers and small engineering teams already using
one or more coding agents. They understand agent-assisted development but must
manually reproduce project instructions, document templates, approval rules,
and validation commands for each repository.

V4's current platform users are people and Agents already developing with
Codex, Hermes, and OpenClaw. All three platforms are part of the V4.0 product
baseline, not future adapter targets.

### Future users

- Maintainers who want to distribute a consistent workflow across many projects.
- Agent-platform users on runtimes beyond the V4.0 baseline, such as Claude
  Code or another runtime.
- Third-party adapter authors who want to add another platform or capability
  through the public conformance contract.

## WHY

The repository has strong workflow knowledge and an increasingly executable
core, but adoption still requires a person to understand the repository,
identify authoritative documents, copy the correct Skills, create a Manifest,
and translate the process into platform-specific instructions.

That is a handbook consumption model. It does not yet provide a complete
product journey from discovery through installation, initialization, Agent
execution, verification, and upgrade.

The concrete product problem is therefore:

> A user or Agent cannot reliably install and operate the complete workflow in
> another project without manually reconstructing how its documents, Policy,
> Skills, templates, CLI, and platform mappings fit together.

## WHY NOW

- Workflow 3.1 has stabilized the Policy, Manifest, Candidate, Review, Receipt,
  and evidence boundaries enough to serve as a product kernel.
- The current Skills reveal both the value of capability packaging and the risk
  of copying rules into long, drifting prompt documents.
- The V4 graph exploration showed that better orchestration alone would create
  a runtime-oriented project while leaving installation and Skill distribution
  unresolved.
- The next release can now prioritize adoption and distribution without first
  inventing another lifecycle model.

## UNDERLYING LOGIC

The product works by separating one workflow contract into consumable layers:

```text
Principles and Handbook
        ↓
Policy + Graph + Schemas
        ↓
Thin, composable Skills
        ↓
Platform Adapters
        ↓
Installable Project Kit
        ↓
Manifest-bound execution and evidence
```

The machine-readable layers define truth. Skills guide an Agent through a
bounded capability without redefining thresholds or lifecycle rules. Adapters
package those same capabilities for each platform. The CLI proves that an
adopted project is complete, compatible, and correctly configured.

Graph Engineering remains useful, but its role is to route Skills and validate
state transitions. It is not the product users must operate as a standalone
runtime.

## ANTI-POSITIONING

- The product is not a general-purpose agent runtime or distributed scheduler;
  existing platforms execute Agent turns and tools.
- The product is not a static handbook; documentation explains the system but
  is not the installation or execution interface.
- The product is not a prompt collection; Skills have typed inputs, outputs,
  dependencies, evidence, and failure behavior.
- The product is not an IDE or coding-agent replacement; it governs and equips
  agents already selected by the user.
- The product is not a project-management system; it can integrate with task
  systems without replacing them.
- The product does not automatically commit, push, merge, deploy, release, or
  send external messages without explicit authority.

## PRODUCT PROMISE

> Install once, initialize a project, let the Agent discover the correct
> workflow capabilities, and verify that every lifecycle transition follows the
> same evidence-bound contract across supported platforms.

## V4 ROADMAP

### V4.0 — Product kernel and adoption

- Define the Workflow Kit bundle contract.
- Establish one canonical source for Policy, Graph, Schemas, and Skill metadata.
- Provide a complete Skill catalog and capability coverage matrix.
- Provide initialization, health-check, and migration user journeys.
- Ship official Codex, Hermes, and OpenClaw adapters from the same canonical
  sources, with shared conformance fixtures and per-platform smoke evidence.
- Archive or clearly isolate superseded handbook material.

### V4.x — Distribution and ecosystem

- Add versioned bundles for platforms beyond Codex, Hermes, and OpenClaw.
- Add compatibility and upgrade paths.
- Add conformance fixtures for third-party adapters and Skills.
- Improve discovery, documentation generation, and release automation.

### Later — Advanced orchestration

- Add richer graph execution, checkpoint, parallel join, and recovery features
  only when required by demonstrated adoption use cases.
- Keep advanced runtime behavior optional and outside the minimum Project Kit.
