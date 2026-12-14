# Antigravity Platform Mapping

> Chinese version: [antigravity-zh.md](antigravity-zh.md)

This mapping connects Antigravity to the platform-neutral
[core lifecycle](../workflow/core-lifecycle.md) without redefining Tier gates
or authorization boundaries.

## 1. Loading Shared Skills and Rules

- **Skills**: symlink active directories under `skills/` (excluding `archive/`)
  into `~/.agents/skills/` using `scripts/install_skills.sh` with
  `config/tools.json`. Workspace-level `.agents/skills/` is also discovered
  hierarchically.
- **Rules**: Antigravity reads `AGENTS.md` automatically at workspace and
  project roots.
- **Reviewer agents**: delegate independent review to a separate read-only
  subagent (`research` or a custom read-only subagent using the prompt in
  `agents/workflow-artifact-reviewer.md` or
  `agents/workflow-technical-reviewer.md`).

## 2. Irreversible-Command Guard

Antigravity enforces `PreToolUse` hooks configured in `~/.gemini/config/hooks.json`
globally (or `<workspace>/.agents/hooks.json` for a single workspace). Use the
template at
[`config/hooks/antigravity-hooks.example.json`](../../config/hooks/antigravity-hooks.example.json)
and replace `<AEW_REPO_ROOT>` with your local checkout path.

Important protocol note: user and workspace `hooks.json` hooks fail open on
non-zero exit codes. `scripts/guard_irreversible.py --protocol antigravity`
therefore reads `toolCall.args.CommandLine` from `stdin`, always exits `0`, and
emits strict JSON `{"decision": "deny", "reason": "..."}` on `stdout` when a
command matches [`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json).

## 3. Authority Boundaries

- Passing tests, plan approval, or artifact review never authorizes `git commit`,
  `git push`, `merge`, `deploy`, `release`, or external communication.
- Never bypass an approval gate by changing tool flags, permission modes, or
  switching agents.

## 4. Smoke Check

1. Run `./scripts/install_skills.sh --tool antigravity --dry-run` and install
   manually.
2. Merge `config/hooks/antigravity-hooks.example.json` into
   `~/.gemini/config/hooks.json` (global) or `<workspace>/.agents/hooks.json`
   (workspace-only).
3. Trigger `prd-authoring` in a session and confirm it loads from the symlinked
   repository source.
4. Attempt `git push --dry-run` via `run_command` and confirm the hook returns
   `decision: "deny"`.
