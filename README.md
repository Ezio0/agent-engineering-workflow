# Agent Engineering Workflow

> A platform-neutral, executable workflow for delivering agent-assisted
> software from positioning through reviewed commit and retrospective.

[中文](README.zh.md) · [Quickstart](QUICKSTART.md) ·
[Core lifecycle](docs/workflow/core-lifecycle.md) ·
[Policy](config/workflow-policy.json)

## What It Provides

- One machine-readable T0–T3 contract.
- Explicit project Manifests instead of modification-time document discovery.
- Review-before-commit using canonical Candidate and Review IDs.
- Policy-enforced reviewer roles and implementer/reviewer separation.
- Commit Receipt verification against the approved Git tree and untampered Review.
- Schema-valid, incident-first T3 evidence and follow-up auditing.
- Executable T1 and T2 examples.
- Platform mappings for Hermes, Codex, Claude Code, and OpenClaw.

## Quick Validation

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
python3 scripts/check_workflow.py check --project-root .
```

Run tests:

```bash
python3 -B -m pytest -p no:cacheprovider -q
```

## Canonical Workflow

The normative lifecycle is
[Platform-Neutral Core Lifecycle](docs/workflow/core-lifecycle.md).
Executable Tier rules and thresholds live in
[`config/workflow-policy.json`](config/workflow-policy.json).

```text
Positioning → PRD → Spec → Plan → Test Plan
→ Implementation → Candidate → Review
→ Authorized Commit → Commit Receipt → Retro
```

T0 and T1 use the lean requirements declared by Policy. T3 is an emergency
lane that begins with an incident record.

## Platform Mappings

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)

Mappings explain runtime mechanics. They cannot redefine the universal Tier
contract or approval lifecycle.

## Repository Structure

| Path | Purpose |
|---|---|
| `config/` | Versioned workflow data and thresholds |
| `core/` | Platform-neutral engine logic |
| `scripts/` | CLI adapters and compatibility tools |
| `docs/workflow/` | Canonical lifecycle |
| `docs/platforms/` | Runtime mappings |
| `docs/prd`, `docs/specs`, `docs/impact` | Active product/design documents |
| `examples/` | Executable T1 and T2 fixtures |
| `tests/` | Unit and integration coverage |

Numbered handbook directories are retained as historical/reference material
during migration. When they conflict with the canonical lifecycle or Policy,
the canonical sources win.

## Current Version

Workflow model: **3.1.0**.

## License

MIT — see [LICENSE](LICENSE). Legal attribution and factual repository
ownership are intentionally preserved.
