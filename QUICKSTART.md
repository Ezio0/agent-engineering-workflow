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

## T2

Use `examples/full-t2/` as the executable skeleton:

```text
Positioning → PRD → Spec → Plan → Test Plan
```

After the gates pass, follow
[`docs/workflow/core-lifecycle.md`](docs/workflow/core-lifecycle.md) for
Candidate creation, Review, authorized commit, and Receipt verification.

## Platform Use

Universal rules are independent of runtime. See:

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)
