import pytest

from core.workflow_classification import TierAssessment
from core.workflow_manifest import load_manifest
from core.workflow_policy import load_policy
from core.workflow_validation import validate_workflow

from test_workflow_manifest import write_manifest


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


@pytest.mark.parametrize("declared", ["T0", "T1", "T2"])
def test_t3_suggestion_cannot_be_downgraded_to_normal_tier(
    tmp_path, project_root, declared
):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(
        tmp_path,
        tier_decision={
            "declared": declared,
            "suggested": "T3",
            "justification": "attempted emergency downgrade",
            "approved_by_role": "human-owner",
            "approved_at": "2026-08-10T00:00:00Z",
        },
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
        assessment=TierAssessment("T2", 1, 20, ["direct-change"]),
    )
    downgrade = next(
        result
        for result in report.results
        if result.check_id == "tier.downgrade-approved"
    )
    assert not downgrade.passed
    assert "cannot be downgraded" in downgrade.message


def test_normal_suggestion_can_escalate_to_t3(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(
        tmp_path,
        tier_decision={"declared": "T3", "suggested": "T2"},
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
        assessment=TierAssessment("T2", 1, 20, ["direct-change"]),
    )
    downgrade = next(
        result
        for result in report.results
        if result.check_id == "tier.downgrade-approved"
    )
    assert downgrade.passed


def test_json_report_has_stable_fields(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(tmp_path)
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    payload = report.as_dict()
    assert payload["policy_version"] == "3.1.0"
    assert payload["declared_tier"] == "T1"
    assert isinstance(payload["gate_results"], list)


def test_required_policy_role_must_have_actor(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(
        tmp_path,
        roles={
            "human-owner": "owner-1",
            "authorized-committer": "committer-1",
        },
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert any(
        result.check_id == "role.technical-reviewer.assigned" and not result.passed
        for result in report.results
    )


def test_manifest_suggested_tier_cannot_hide_live_t2(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(tmp_path)
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
        assessment=TierAssessment("T2", 2, 40, ["cross-module"]),
    )
    assert not report.passed
    assert any(
        result.check_id == "tier.suggested-covers-worktree" and not result.passed
        for result in report.results
    )
    assert report.as_dict()["computed_suggested_tier"] == "T2"
