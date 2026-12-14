import json

from core.workflow_manifest import load_manifest
from core.workflow_policy import load_policy
from core.workflow_validation import validate_workflow


def test_t1_empty_shell_fails_structure(tmp_path, project_root):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "lean.md").write_text("# Lean\n", encoding="utf-8")
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    payload = {
        "schema_version": "1.0",
        "workflow_version": "4.0.0",
        "task_id": "TASK-SHELL",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["src/app.py"],
        "artifacts": {"lean_scope": ["docs/lean.md"]},
        "incidents": [],
    }
    path = workflow / "manifest.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert any(
        result.check_id == "artifact.lean_scope.structure" for result in report.results
    )


def _validate_lean(tmp_path, project_root, content):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "lean.md").write_text(content, encoding="utf-8")
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    payload = {
        "schema_version": "1.0",
        "workflow_version": "4.0.0",
        "task_id": "TASK-STRUCTURE",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["src/app.py"],
        "artifacts": {"lean_scope": ["docs/lean.md"]},
        "incidents": [],
    }
    path = workflow / "manifest.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )


def test_fenced_headings_do_not_satisfy_structure(tmp_path, project_root):
    headings = [
        "Scope",
        "Acceptance Criteria",
        "Critical Journeys",
        "Test Boundary",
        "Review Boundary",
        "Commit Boundary",
    ]
    content = (
        "# Lean\n\n```markdown\n"
        + "\n".join(
            "## %s\nsubstantive-looking body text" % heading for heading in headings
        )
        + "\n```\n"
    )
    report = _validate_lean(tmp_path, project_root, content)
    assert not report.passed


def test_heading_substring_does_not_satisfy_required_heading(tmp_path, project_root):
    content = """# Lean

## No scope defined here
This section deliberately contains enough body text to look substantive.
## Acceptance Criteria
This section deliberately contains enough body text to look substantive.
## Critical Journeys
This section deliberately contains enough body text to look substantive.
## Test Boundary
This section deliberately contains enough body text to look substantive.
## Review Boundary
This section deliberately contains enough body text to look substantive.
## Commit Boundary
This section deliberately contains enough body text to look substantive.
"""
    report = _validate_lean(tmp_path, project_root, content)
    assert not report.passed
    assert any(
        result.check_id == "artifact.lean_scope.heading.scope" and not result.passed
        for result in report.results
    )


def test_required_heading_without_body_fails(tmp_path, project_root):
    content = """# Lean

## Scope
## Acceptance Criteria
Enough content for acceptance criteria to be considered substantive.
## Critical Journeys
Enough content for critical journeys to be considered substantive.
## Test Boundary
Enough content for the test boundary to be considered substantive.
## Review Boundary
Enough content for the review boundary to be considered substantive.
## Commit Boundary
Enough content for the commit boundary to be considered substantive.
"""
    report = _validate_lean(tmp_path, project_root, content)
    assert not report.passed
