# Quickstart

> Run a real T1 or T2 workflow check in under five minutes.

[中文](QUICKSTART.zh.md)

## Prerequisites

- Python 3.9 or newer
- Git

## Run the Included Examples

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
```

Both commands should end with `PASS`.

## Start a New Project

Copy the minimal T1 fixture or create these files:

```text
.workflow/manifest.json
docs/lean-scope.md
```

The Manifest declares:

- workflow and Schema versions
- Task ID
- suggested and declared Tier
- approval role and time
- concrete actor identity for every Policy-required role
- exact project-relative Target Files for the active task
- exact artifact paths

A T1 lean scope must include the bounded scope, acceptance criteria, critical
user journeys, test boundary, Review boundary, and commit boundary.

Validate it with:

```bash
python3 scripts/check_workflow.py check --project-root <project>
```

## Classify Current Work

```bash
python3 scripts/check_workflow.py classify --project-root <project>
```

Thresholds and path matchers come from `config/workflow-policy.json`; they are
not hardcoded in the engine or repeated here. Record the decision in the
Manifest. A downgrade requires a reason and Human owner approval.

`check` recomputes the current worktree classification. A recorded suggestion
that is lower than the live worktree result fails validation.

## T2

Use `examples/full-t2/` as the executable skeleton:

```text
Positioning → PRD → Spec → Plan → Test Plan
```

After the gates pass, follow
[`docs/workflow/core-lifecycle.md`](docs/workflow/core-lifecycle.md) for
Candidate creation, Review, authorized commit, and Receipt verification.

The evidence commands require explicit actor identities:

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

# The authorized committer commits the exact staged Candidate here.

python3 scripts/check_workflow.py receipt \
  --project-root <project> \
  --candidate candidate.json \
  --review review.json \
  --committer-id <manifest-assigned-committer-id> \
  --commit HEAD > receipt.json
```

Candidate generation binds the current Manifest hash and actor assignments to
the Candidate tree. Review and Receipt reload that same Manifest; actor IDs are
auditable claims and require platform authentication when identity proof is
needed.

Use one task per Git worktree so that one active Manifest and staged Candidate
cannot collide with another task.

## Platform Use

Universal rules are independent of runtime. See:

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)
