# ADR 0007: Qoder Plugin Packaging

> Chinese version: [0007-qoder-plugin-packaging-zh.md](0007-qoder-plugin-packaging-zh.md)

## Status

Accepted (2026-09-12; updated for 4.0.0 standards library on 2026-12-14).

## Context

Qoder IDE and CLI support local plugin import, user/project-level Skills, custom
agents, and `PreToolUse` hooks. This repository owns one canonical set of active
Skills and two read-only reviewer agents shared across Codex, Claude Code,
Antigravity and Qoder. Duplicating Skills under `.qoder/` would create drift.

## Options

1. Documentation-only mapping: manual copy, prone to drift.
2. Duplicate Skills under `.qoder/`: breaks single source of truth.
3. Root `.qoder-plugin/plugin.json` referencing the active Skill directories and
   both reviewer agents, paired with `scripts/install_skills.sh` and
   `config/hooks/qoder-settings.example.json` for user-level hooks.

## Decision

Use `.qoder-plugin/plugin.json` exporting only the seven active Skill
directories and two read-only reviewer agents, excluding archived Skills. Keep
hook configuration outside the plugin manifest in
`config/hooks/qoder-settings.example.json` so the user installs hooks explicitly
into `~/.qoder/settings.json`. Document local plugin import, optional CLI
validation, and symlink/project-level fallback in `docs/platforms/qoder.md`.

## Consequences

Packaging is inspectable and testable offline via
`tests/integration/test_qoder_plugin.py`. Active Skills bundle their own
`references/` so symlinked or cached installs do not depend on archived
handbook directories. Native Qoder IDE loading and hook smoke tests still
require execution in an environment with Qoder installed.

## References

- [Qoder platform mapping](../platforms/qoder.md)
- [Workflow slimming plan](../plans/2026-12-14-workflow-slimming.md)
- [Qoder IDE plugins](https://docs.qoder.com/extensions/plugins)
- [Plugin format](https://docs.qoder.com/cli/plugins-reference)
