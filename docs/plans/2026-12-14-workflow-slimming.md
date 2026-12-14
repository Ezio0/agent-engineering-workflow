# Agent Engineering Workflow Slimming Plan (R2)

| Item | Content |
|---|---|
| Status | **R2, plan and decisions approved by the human owner (2026-12-14)**; each irreversible action still requires separate authorization |
| Repository | `agent-engineering-workflow` (main `bf2cfc5`, public GitHub repository, MIT) |
| Working branch | `chore/workflow-slimming`, worktree `.worktrees/workflow-slimming` |
| Location | `docs/plans/2026-12-14-workflow-slimming.md` (English) and `-zh.md` (Chinese) |
| Process basis | Lean/refactoring exception of the global rules (D1): this plan + full verification + independent review; no separate Positioning/PRD/Spec |

## 1. Goal

Shrink AEW from an "executable workflow product" into a **personal engineering standards library**:
one rule set, one set of skills shared by every coding tool, and one deterministic guard for
irreversible actions. Keep the documentation discipline that is actually used; archive unused machinery.

**Tool scope**: Codex, Claude Code, Antigravity and Qoder (confirmed by the owner on 2026-12-14; no
other tool is in use). The tool list lives in `config/tools.json`. Adding or retiring a tool changes
only that configuration and the matching platform mapping, never the skill content.

**Success criteria**

- A new project can follow its Tier without a Manifest or Candidate;
- All four tools load the same skill source instead of maintaining copies;
- One irreversible-command list is enforced in all four tools by hooks or an equivalent mechanism;
- Archived content remains traceable and nothing is lost;
- Full tests, repository self-check, bilingual lint and content-neutrality checks pass.

**Non-goals**: no rewrite of the Tier model; no changes to EgoZone; no work on GEW; no change to the
global rule that only Claude Code and Codex may modify `.py` files.

## 2. Current inventory (read-only check, 2026-12-14)

| Area | Current state |
|---|---|
| `core/` + `scripts/` | 3,693 lines of Python; largest: `gate-check.py` 835, `artifact_review.py` 487, `workflow_validation.py` 475, `workflow_evidence.py` 303 |
| `tests/` | 2,682 lines |
| `skills/` | 10 skills, 1,930 lines of SKILL.md |
| `docs/00–12, 90` | 14 numbered legacy handbook directories, about 840 KB, bilingual; EgoZone links to `docs/11-governance` by GitHub URL |
| `docs/platforms/` | Hermes, Codex, Claude Code (7 lines), OpenClaw; no Antigravity; the Qoder mapping exists only on the gpt6 branch |
| CI | `workflow-ci.yml`, `bilingual-lint.yml` |

**Worktrees and branches**

| Worktree / branch | State | Disposition |
|---|---|---|
| `feature/hermes-delivery-graph-adapter` | **Local branch and worktree deleted on 2026-12-14** (authorized); the same branch still exists on `origin` (`5b46d92`) | Remote deletion requires separate authorization |
| `delivery-graph-orchestrator` @ `dadd375` | Merged into main, clean | Remove worktree, delete branch |
| `workflow-graph-v4` @ `11643af` | 37 uncommitted entries, 21 identical to main; unique uncommitted content: ADR 0003–0005 (EN/ZH), `workflow-kit-v4` PRD/Spec/Impact/Plan (EN/ZH), `docs/roadmap/agent-workflow-kit.md` | Copy unique content to `docs/archive/workflow-kit-v4/`, then remove worktree and delete branch |
| `qoder-and-verification-hardening` @ `e27c49a` | Ancestor of the gpt6 branch, fully contained in it | Remove worktree, delete branch |
| `wt/gpt6-skills-optimization` @ `6c9218c` | 59 files, +4,382/−1,483 | Harvest per D2, tag `archive/gpt6-skills-optimization`, remove worktree, delete branch |
| `wip/adopt-workflow-3-1` @ `9d5eab4` | One unique commit (2026-08-12, "preserve local workflow 3.1 adoption"), no worktree | Tag `archive/adopt-workflow-3-1`, then delete branch |

Uncommitted `.workflow/` review evidence from the worktrees (262 files) has been copied unchanged to the local `.worktrees/_archive/` directory (ignored by `.gitignore`; not published).

## 3. Disposition

### 3.1 Keep

| Content | Handling |
|---|---|
| T0–T3 tiers, `config/workflow-policy.json`, `core/workflow_policy.py`, `workflow_classification.py` | Keep; Candidate/Receipt become optional instead of required (D3) |
| `docs/workflow/core-lifecycle.md` | Rewrite as a lean lifecycle; remove mandatory Candidate/Receipt/Delivery Graph sections |
| Seven skills: `product-positioning`, `prd-authoring`, `spec-authoring`, `plan-authoring`, `test-plan-authoring`, `review-gate`, `project-governance` | Keep; adopt the `references/` structure from the gpt6 branch |
| `agents/workflow-artifact-reviewer.md` and `workflow-technical-reviewer.md` from the gpt6 branch | Harvest as independent reviewer agents shared by all four tools |
| Qoder packaging from the gpt6 branch: `.qoder-plugin/plugin.json`, `test_qoder_plugin.py`, ADR 0007 | Harvest; the manifest lists only the seven skills and two reviewer agents |
| Bilingual documentation and `bilingual_lint.py --strict` | **Keep all** (D4); every new document is added as an EN/ZH pair |
| `content_neutrality` check, `examples/` | Keep; update for the new Policy |

### 3.2 Archive (move, never delete)

| Content | Destination |
|---|---|
| `skills/orchestrate-delivery-graph/`, `config/delivery-graph.json`, `core/artifact_review.py` and its tests | `skills/archive/`, `config/archive/`, `core/legacy/`, `tests/legacy/` (not collected by default) |
| `skills/global-launch-review/` | `skills/archive/` |
| `skills/multi-agent-coordination/` | `skills/archive/`; merge "one worktree per agent, rebase before commit" into `project-governance` |
| `scripts/gate-check.py` | `scripts/archive/` |
| Numbered handbooks `docs/00–12, 90` and `docs/agent_engineering_workflow_*_v1.0_*.md` | `docs/archive/handbook-v2/`; first extract still-valid content from `10-coding-practices` and `90-pitfalls` into skill references |
| `_index_en.md` / `_index_zh.md` in `docs/11-governance` and `docs/90-pitfalls` | **Keep in place as redirect pages** to the archive (serves EgoZone links per D5 and `bilingual_lint` R5) |
| `docs/platforms/hermes.md`, `openclaw.md` | `docs/archive/platforms/` |
| Candidate / Receipt code | Only de-mandated now; code retained and re-evaluated after three months without use (D3) |

### 3.3 Add

| Content | Description |
|---|---|
| `config/tools.example.json` | Tool registry: skills directory, agents directory, rule file and hook mechanism per tool. The real configuration with local paths is not committed |
| Platform mappings (each as an EN/ZH pair): `antigravity` (new), `qoder` (rewritten for the lean flow), `claude-code` (completed), `codex` (updated), `mapping-template` (checklist for adding a tool) | Describe only how each tool loads skills, agents, rules and hooks; never redefine the workflow |
| `scripts/install_skills.sh` | Reads `config/tools.json` and symlinks `skills/*` and `agents/*` into each tool's directories; Qoder can also use local plugin import. The script writes under `~/` and is **run by the owner** |
| `config/guard/irreversible-commands.json` + `scripts/guard_irreversible.py` | The single deny list and pure-function decision, called by the hook of every tool |
| `config/hooks/` with one template per tool | Claude Code `PreToolUse`; Antigravity `hooks.json` `PreToolUse`; Qoder `~/.qoder/settings.json` `PreToolUse`; Codex command rules or approval policy of the current version. Verify against official documentation before implementation |

## 4. Owner decision record (2026-12-14)

| # | Decision |
|---|---|
| D1 | Lean process: this plan + full verification + independent review |
| D2 | Harvest skill slimming, reviewer agents and Qoder packaging from the gpt6 branch; tag the rest as archive |
| D3 | De-mandate Candidate/Receipt now; keep the code |
| D4 | **Keep all documentation bilingual (EN/ZH)** |
| D5 | Redirect pages in place; no change to EgoZone |
| D6 | Delete the Hermes branch directly; local copy deleted, remote requires separate authorization |
| Global AGENTS.md | Adopted from the draft (written on 2026-12-14; original backed up outside the repository) |
| `.py` permission | Unchanged: only Claude Code and Codex may modify `.py` files |

## 5. Implementation order

| Phase | Content | Executor | Irreversible actions |
|---|---|---|---|
| P0 | Copy unique v4 documents; handle worktrees, branches and tags per section 2 | Document copy by Antigravity; each git action separately authorized | **Yes**: branch deletion, worktree removal, tagging |
| P1 | Moves per 3.2; rewrite core-lifecycle, Policy, AGENTS.md, README (EN/ZH); update CI | Documents and configuration by Antigravity; `.py` moves and edits by Claude Code / Codex | No |
| P2 | Additions per 3.3 | Documents and configuration by Antigravity; `guard_irreversible.py`, `install_skills.sh`, `test_qoder_plugin.py` by Claude Code / Codex | No |
| P3 | Full verification + independent review | Reviewer agent (not the author) | No |
| P4 | Commit; pushing to the public repository is decided separately | Executed after owner authorization | **Yes** |

## 6. Verification

| Check | Method | Pass criterion |
|---|---|---|
| Full tests | `python3 -B -m pytest -p no:cacheprovider -q` | All pass; `tests/legacy/` not collected |
| Examples and self-check | `check_workflow.py check` on `examples/minimal-t1`, `examples/full-t2`, `.` | Pass |
| Bilingual | `python3 scripts/bilingual_lint.py --strict .` | Pass |
| Content neutrality | `python3 scripts/check_content_neutrality.py` | Pass |
| Links | Relative link check inside the repository; both redirect pages exist | No broken links |
| Guard | Unit tests for `guard_irreversible.py`: deny `git push`, `git push --force`, `bash scripts/deploy.sh`, `launchctl kickstart`; allow `git status`, `git diff`, `pytest` | All as expected |
| Tool registry | Every registered tool has an EN/ZH platform mapping and a hook template; the Qoder manifest matches the seven skills | All as expected |
| Hook smoke test | The owner tries `git push --dry-run` once in each of the four tools | Blocked in all |
| Skill loading | Trigger `prd-authoring` once in each tool and confirm the same source is loaded; archived skills do not appear in the Qoder plugin | All pass |
| Hygiene | `git diff --check`; file inventory comparison before and after archiving | No whitespace errors, no lost files |

## 7. Impact and rollback

- **GEW**: read-only reference without runtime dependency; unaffected.
- **EgoZone**: links are served by the redirect pages; its CI does not call AEW scripts.
- **Public repository**: README/CHANGELOG (EN/ZH) explain the 4.0 "standards library" form and archive paths.
- **Rollback**: moves only, no deletion; main is unchanged before P4; deleted branches remain recoverable through tags, and the Hermes branch still exists on the remote.

## Scope

Shrink Agent Engineering Workflow from an executable workflow engine to a
platform-neutral 4.0.0 engineering standards library shared by Codex, Claude
Code, Antigravity, and Qoder. Archive unused delivery-graph orchestration,
retired platforms (Hermes, OpenClaw), legacy `gate-check.py`, and v2 numbered
handbooks while keeping bilingual redirect pages, optional Candidate/Receipt
CLI tools, and a shared deterministic irreversible-command guard.

## Acceptance Criteria

- Policy `4.0.0` sets `commit_evidence.candidate_required = false` and
  `receipt_required = false` while preserving optional CLI commands.
- Seven self-contained active Skills and two read-only reviewer agents are
  exported consistently for all four registered tools (`config/tools.example.json`
  and `.qoder-plugin/plugin.json`), with zero `SKILL.md` files under `skills/archive/`.
- `config/guard/irreversible-commands.json` and `scripts/guard_irreversible.py`
  enforce the single deny list across Claude Code, Antigravity, Qoder, and Codex
  hook protocols.
- Active tests, legacy tests (`--run-legacy`), T1/T2/self workflow checks,
  strict bilingual lint, content-neutrality scan, relative link check, and
  `git diff --check` all pass.

## Critical Journeys

1. An engineer runs `scripts/install_skills.sh` with `config/tools.json` to
   symlink the seven active Skills and two reviewer agents into Codex, Claude
   Code, Antigravity, and Qoder from one source.
2. An agent attempts an irreversible command (`git push`, `deploy.sh`,
   `launchctl`, `pkill -f`) in any of the four tools and is deterministically
   blocked by `scripts/guard_irreversible.py`.
3. A contributor opens an external link to `docs/11-governance/` or
   `docs/90-pitfalls/` and reaches the archived handbook cleanly via the
   bilingual redirect page.

## Test Boundary

Run `python3 -B -m pytest -p no:cacheprovider -q` (active suite) and
`--run-legacy` (archived suite), `scripts/check_workflow.py check` on
`examples/minimal-t1`, `examples/full-t2`, and `.`, `scripts/bilingual_lint.py --strict .`,
`scripts/check_content_neutrality.py`, a relative Markdown link check across
active docs, and `git diff --check`. Native tool hook smoke tests (`git push --dry-run`)
and home-directory symlink installation are executed locally by the human owner.

## Review Boundary

An independent Technical reviewer (distinct from the implementing session)
reviews the full diff, verification results, and scope boundaries before commit
authorization. Passing checks do not substitute for independent review.

## Commit Boundary

This task does not authorize `git commit`, `git push`, `merge`, `deploy`,
`release`, or external communication. Each irreversible action requires separate
explicit authorization from the human owner.

