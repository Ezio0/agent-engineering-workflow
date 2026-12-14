# Quickstart

> Install the shared Skills and irreversible-command guard across your coding
> tools, and run the optional workflow checks.

[中文](QUICKSTART.zh.md)

## Prerequisites

- Python 3.9 or newer
- Git

## 1. Install Shared Skills and Reviewer Agents

Copy the example tool registry and adjust any local paths if needed (keep
`config/tools.json` untracked):

```bash
cp config/tools.example.json config/tools.json
./scripts/install_skills.sh --dry-run
./scripts/install_skills.sh
```

This symlinks all seven active Skills (and both read-only reviewer agents where
directory-based loading is supported) for Codex, Claude Code, Antigravity, and
Qoder from this single checkout. For Qoder IDE you can also import this
repository folder directly via `.qoder-plugin/plugin.json`.

## 2. Connect the Irreversible-Command Guard

Test the shared rule file locally:

```bash
python3 scripts/guard_irreversible.py --command "git status"      # exit 0 (allow)
python3 scripts/guard_irreversible.py --command "git push origin" # exit 2 (block)
```

Then merge the matching template from `config/hooks/` into each tool's hook
configuration (replacing `<AEW_REPO_ROOT>` with your checkout path):

- **Codex**: `config/hooks/codex-hooks.example.json` (`~/.codex/hooks.json`) and
  `config/hooks/codex-execpolicy.example.rules`
- **Claude Code**: `config/hooks/claude-code-settings.example.json`
  (`~/.claude/settings.json`)
- **Antigravity**: `config/hooks/antigravity-hooks.example.json`
  (`~/.gemini/config/hooks.json` globally, or `<workspace>/.agents/hooks.json`)
- **Qoder**: `config/hooks/qoder-settings.example.json`
  (`~/.qoder/settings.json`)

Smoke-test by trying `git push --dry-run` in each tool and confirming it is
blocked.

## 3. Run the Included Workflow Examples

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
```

Both commands should end with `PASS`.

## 4. Classify and Validate a Project (Optional Manifest)

Projects that use `.workflow/manifest.json` can classify and validate changes:

```bash
python3 scripts/check_workflow.py classify --project-root <project>
python3 scripts/check_workflow.py check --project-root <project>
```

Thresholds and path matchers come from `config/workflow-policy.json`.

## 5. Optional Candidate and Commit Receipt

Candidate and Commit Receipt are optional under 4.0.0. Projects that need
tamper-evident commit records can still run:

```bash
python3 scripts/check_workflow.py candidate \
  --project-root <project> \
  --implementer-id <actor-id> \
  --target <staged-file> \
  --evidence "<test-command>=<evidence-file>" > candidate.json

python3 scripts/check_workflow.py review \
  --project-root <project> \
  --candidate candidate.json \
  --reviewer-role technical-reviewer \
  --reviewer-id <manifest-assigned-reviewer-id> \
  --outcome APPROVED > review.json

# After explicit commit authorization, commit the exact staged tree, then:

python3 scripts/check_workflow.py receipt \
  --project-root <project> \
  --candidate candidate.json \
  --review review.json \
  --committer-id <manifest-assigned-committer-id> \
  --commit HEAD > receipt.json
```

## Platform Mappings

- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [Antigravity](docs/platforms/antigravity.md)
- [Qoder](docs/platforms/qoder.md)
