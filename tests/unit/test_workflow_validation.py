from core.workflow_policy import load_policy
from core.workflow_validation import validate_workflow

from test_workflow_manifest import write_manifest
from core.workflow_manifest import load_manifest


def test_t1_missing_required_artifact_fails(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "other.md").write_text("# Other", encoding="utf-8")
    path = write_manifest(
        tmp_path,
        artifacts={"other": ["docs/other.md"]},
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert "artifact.lean_scope.required" in {
        result.check_id for result in report.results
    }


def test_unapproved_tier_downgrade_fails(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(
        tmp_path,
        tier_decision={"declared": "T1", "suggested": "T2"},
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert any(r.check_id == "tier.downgrade-approved" for r in report.results)


def test_json_report_has_stable_fields(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(tmp_path)
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    payload = report.as_dict()
    assert payload["policy_version"] == "3.0.0"
    assert payload["declared_tier"] == "T1"
    assert isinstance(payload["gate_results"], list)
