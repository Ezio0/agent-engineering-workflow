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
        "workflow_version": "3.0.0",
        "task_id": "TASK-SHELL",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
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
        result.check_id == "artifact.lean_scope.structure"
        for result in report.results
    )
