# Claude Code Platform Mapping

> Chinese version: [claude-code-zh.md](claude-code-zh.md)

This mapping connects Claude Code to the platform-neutral
[core lifecycle](../workflow/core-lifecycle.md) without redefining Tier gates
or authorization boundaries.

## 1. Loading Shared Skills, Agents and Rules

- **Skills**: run `scripts/install_skills.sh --tool claude-code` to symlink
  active `skills/*` (excluding `archive/`) into `~/.claude/skills/`.
- **Reviewer agents**: the same script symlinks
  `agents/workflow-artifact-reviewer.md` and
  `agents/workflow-technical-reviewer.md` into `~/.claude/agents/` so independent
  reviews run in a separate read-only subagent.
- **Rules**: Claude Code reads `CLAUDE.md` (and workspace `AGENTS.md` when
  referenced). Keep project-specific deploy and authority clauses intact.

## 2. Irreversible-Command Guard

Merge [`config/hooks/claude-code-settings.example.json`](../../config/hooks/claude-code-settings.example.json)
into `~/.claude/settings.json` (replacing `<AEW_REPO_ROOT>` with your local
checkout path). Before any `Bash` tool call, Claude Code pipes JSON to
`scripts/guard_irreversible.py --protocol claude`. When a command matches
[`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json),
the script prints the reason to `stderr` and exits with code `2`, which hard-blocks
the tool call.

## 3. Authority Boundaries

- Do not pass `--permission-mode acceptEdits`, `--dangerously-skip-permissions`,
  or equivalent flags to bypass a required human approval gate.
- Pre-declared subagent tool whitelists (`--allowedTools`) grant only the
  declared task scope and never authorize irreversible actions outside it.
- Passing tests or an approved review never authorizes `git commit`, `git push`,
  `merge`, `deploy`, `release` or external communication.

## 4. Smoke Check

1. Run `./scripts/install_skills.sh --tool claude-code --dry-run` and install
   manually.
2. Merge `config/hooks/claude-code-settings.example.json` into
   `~/.claude/settings.json`.
3. Trigger `prd-authoring` and confirm it loads from the symlinked source.
4. Attempt `git push --dry-run` via `Bash` and confirm the hook blocks it with
   exit code `2`.
