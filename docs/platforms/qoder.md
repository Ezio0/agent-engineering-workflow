# Qoder Platform Mapping

> Chinese version: [qoder-zh.md](qoder-zh.md)

This mapping exposes the 4.0.0 standards library to Qoder IDE and CLI through
local plugin import, user-level symlinks, read-only reviewer agents, and a
deterministic `PreToolUse` hook. The
[core lifecycle](../workflow/core-lifecycle.md) remains the source of workflow
behavior.

## 1. Loading Shared Skills and Reviewer Agents

Choose one of two equivalent paths pointing to the same repository checkout:

1. **Local plugin import (IDE)**: open Qoder's plugin marketplace, select
   **+ Create Plugin** → import a local folder, and choose the repository root
   containing [`.qoder-plugin/plugin.json`](../../.qoder-plugin/plugin.json).
   Confirm that all seven active Skills and both read-only reviewer agents load
   and no archived Skill appears.
2. **User-level symlink (IDE + CLI)**: run `scripts/install_skills.sh --tool qoder`
   to symlink `skills/*` (excluding `archive/`) into `~/.qoder/skills/` and
   `agents/*.md` into `~/.qoder/agents/`. For project-level fallback, place them
   under `.qoder/skills/` and `.qoder/agents/`.

When running optional workflow CLI checks from a project worktree, keep
`workflow_source_root` (this repository) and `target_project_root` (the target
worktree) explicit so a plugin cache is never mistaken for the target project.

Optional CLI validation when Qoder CLI is installed:

```bash
qoder plugins validate "$workflow_source_root"
```

## 2. Irreversible-Command Guard

Configure a `PreToolUse` hook in `~/.qoder/settings.json` using
[`config/hooks/qoder-settings.example.json`](../../config/hooks/qoder-settings.example.json)
(replacing `<AEW_REPO_ROOT>` with your local checkout path). On a blocked
command matching [`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json),
`scripts/guard_irreversible.py --protocol qoder` writes the reason to `stderr`
and exits with code `2` to halt execution.

## 3. Instructions and Authority Boundaries

- Qoder reads the target project's `AGENTS.md` directly. Inspect `.qoder/rules`
  on conflicts so local rules never weaken workflow gates.
- Quest Agent and Experts modes differ in command approval behavior; automatic
  execution in either mode never substitutes for human authorization of
  irreversible actions. Keep reviewer agents strictly read-only.
- Clicking **Accept** on a diff, approving a terminal command, and approving a
  review are separate actions. None grants `git commit`, `git push`, `merge`,
  `deploy`, `release` or external-message authority.

## 4. Verification Status and Smoke Check

Static package contracts are verified offline by
`tests/integration/test_qoder_plugin.py`. Native Qoder IDE import and CLI
validation were **not executed** in this environment because Qoder is outside
the test sandbox. Run the native smoke check locally:

1. Confirm all 7 active Skills and 2 read-only reviewer agents load without any
   archived Skill.
2. Trigger `prd-authoring` and verify it reads from the shared repository source.
3. Attempt `git push --dry-run` and confirm the `PreToolUse` hook blocks it with
   exit code `2`.
