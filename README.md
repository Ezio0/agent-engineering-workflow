# Agent Engineering Workflow

> A platform-neutral engineering standards library: one set of rules, one shared
> skill source for every coding tool, and one deterministic guard against
> irreversible commands.

[中文](README.zh.md) · [Quickstart](QUICKSTART.md) ·
[Core lifecycle](docs/workflow/core-lifecycle.md) ·
[Policy](config/workflow-policy.json)

## What It Provides

- One machine-readable T0–T3 Tier contract (`config/workflow-policy.json`).
- Seven self-contained Skills (`skills/`) and two read-only reviewer agents
  (`agents/`) shared across Codex, Claude Code, Antigravity, and Qoder.
- Config-driven skill installation (`config/tools.example.json` +
  `scripts/install_skills.sh`) and Qoder plugin packaging
  (`.qoder-plugin/plugin.json`).
- One shared irreversible-command guard
  (`config/guard/irreversible-commands.json` + `scripts/guard_irreversible.py`)
  with hook templates for every supported tool (`config/hooks/`).
- Optional Manifest, Candidate, Review, and Commit Receipt CLI tools
  (`scripts/check_workflow.py`) for projects that need tamper-evident commit
  records.
- Executable T1 and T2 examples (`examples/`).

## Quick Validation

```bash
python3 -B -m pytest -p no:cacheprovider -q
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
python3 scripts/check_workflow.py check --project-root .
python3 scripts/bilingual_lint.py --strict .
python3 scripts/check_content_neutrality.py
```

## Canonical Workflow

The normative lifecycle is
[Platform-Neutral Core Lifecycle](docs/workflow/core-lifecycle.md).
Executable Tier rules and thresholds live in
[`config/workflow-policy.json`](config/workflow-policy.json).

```text
Positioning → PRD → Spec → Plan → Test Plan
→ Implementation → Verification → Independent Review
→ Authorized Commit → Retro
```

T0 and T1 use lean paths declared by Policy. T3 is an emergency lane starting
with a structured incident record. Candidate and Commit Receipt are optional
under 4.0.0.

## Platform Mappings

- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [Antigravity](docs/platforms/antigravity.md)
- [Qoder](docs/platforms/qoder.md)

Adding another tool uses the [mapping template](docs/platforms/mapping-template.md).
Mappings explain tool integration; they cannot redefine Tier rules or approval
boundaries.

## Repository Structure

| Path | Purpose |
|---|---|
| `skills/` | Seven active self-contained Skills (`skills/archive/` holds retired ones) |
| `agents/` | Two read-only independent reviewer agents |
| `config/` | Workflow Policy, tool registry example, irreversible-command guard, hook templates |
| `core/` | Platform-neutral policy, classification, validation and optional evidence modules (`core/legacy/` holds archived delivery-graph code) |
| `scripts/` | Workflow CLI, irreversible-command guard, skill installer, linters (`scripts/archive/` holds legacy `gate-check.py`) |
| `docs/workflow/` | Canonical lifecycle (EN/ZH) |
| `docs/platforms/` | Tool mappings (EN/ZH); retired platforms are under `docs/archive/platforms/` |
| `docs/archive/` | Archived v2 handbooks (`handbook-v2/`) and historical design records |
| `examples/` | Executable T1 and T2 fixtures |
| `tests/` | Unit and integration tests (`tests/legacy/` holds archived tests, skipped by default) |

## Current Version

Workflow model: **4.0.0** (standards library).

## License

MIT — see [LICENSE](LICENSE). Legal attribution and factual repository
ownership are intentionally preserved.
