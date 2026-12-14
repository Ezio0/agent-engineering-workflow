# Codex Platform Mapping

> Chinese version: [codex-zh.md](codex-zh.md)

This mapping connects Codex to the platform-neutral
[core lifecycle](../workflow/core-lifecycle.md) without redefining Tier gates
or authorization boundaries.

## 1. Loading Shared Skills and Rules

- **Skills**: run `scripts/install_skills.sh --tool codex` to symlink active
  `skills/*` (excluding `archive/`) into `~/.codex/skills/`.
- **Rules**: Codex loads `AGENTS.md` automatically at workspace and repository
  roots.
- **Independent review**: a Codex thread that implemented a change must not act
  as its independent Technical reviewer. Run the review in a separate read-only
  thread using `agents/workflow-artifact-reviewer.md` or
  `agents/workflow-technical-reviewer.md`.

## 2. Irreversible-Command Guard

Codex supports two complementary layers backed by the shared list in
[`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json):

1. **`PreToolUse` hook** (`~/.codex/hooks.json`): merge
   [`config/hooks/codex-hooks.example.json`](../../config/hooks/codex-hooks.example.json)
   (replacing `<AEW_REPO_ROOT>` with your local checkout path) and trust the
   hook via `/hooks`. On a blocked command, `scripts/guard_irreversible.py --protocol codex`
   prints the reason to `stderr` and exits with code `2`.
2. **Execpolicy prefix rules** (`~/.codex/rules/irreversible.rules`): copy
   [`config/hooks/codex-execpolicy.example.rules`](../../config/hooks/codex-execpolicy.example.rules)
   to forbid high-risk command prefixes natively. Test with:

```bash
codex execpolicy check --pretty --rules ~/.codex/rules/irreversible.rules -- git push origin main
```

## 3. Authority Boundaries

- Passing tests, green checks or review approval never authorize `git commit`,
  `git push`, `merge`, `deploy`, `release` or external communication.
- Never bypass a required human gate by changing approval policies or sandbox
  flags.
- Projects that opt into Candidate / Commit Receipt verification may still call
  `scripts/check_workflow.py candidate`, `review`, and `receipt`; they are
  optional under Policy 4.0.0.

## 4. Smoke Check

1. Run `./scripts/install_skills.sh --tool codex --dry-run` and install manually.
2. Configure `~/.codex/hooks.json` (and trust it with `/hooks`) and/or
   `~/.codex/rules/irreversible.rules`.
3. Trigger `prd-authoring` in a Codex thread and confirm it loads from the
   symlinked source.
4. Attempt `git push --dry-run` and confirm Codex blocks execution.
