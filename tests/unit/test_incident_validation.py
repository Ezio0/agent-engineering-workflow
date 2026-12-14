import json
from datetime import datetime, timezone

from core.workflow_manifest import load_manifest
from core.workflow_policy import load_policy
from core.workflow_validation import validate_workflow


def _write_t3_project(root, incident):
    workflow = root / ".workflow"
    incidents = workflow / "incidents"
    incidents.mkdir(parents=True)
    evidence_path = workflow / "test-evidence.json"
    evidence_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "incident_id": "INC-001",
                "commands": [{"command": "pytest", "outcome": "passed"}],
            }
        ),
        encoding="utf-8",
    )
    review_path = workflow / "review.json"
    review_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "incident_id": "INC-001",
                "reviewer_role": "technical-reviewer",
                "reviewer_id": "reviewer-1",
                "outcome": "APPROVED",
                "reviewed_at": "2026-07-20T01:00:00Z",
            }
        ),
        encoding="utf-8",
    )
    payload = {
        "schema_version": "1.0",
        "incident_id": "INC-001",
        "opened_at": "2026-07-20T00:00:00Z",
        "follow_up_deadline": "2026-07-22T00:00:00Z",
        "impact": "Production requests failed for affected users.",
        "eligibility": "Qualifying production emergency requiring a focused fix.",
        "owner_role": "human-owner",
        "reviewer_role": "technical-reviewer",
        "status": "open",
        "test_evidence": ".workflow/test-evidence.json",
        "review": ".workflow/review.json",
        "retro": None,
    }
    payload.update(incident)
    incident_path = incidents / "INC-001.json"
    incident_path.write_text(json.dumps(payload), encoding="utf-8")
    manifest = {
        "schema_version": "1.0",
        "workflow_version": "4.0.0",
        "task_id": "HOTFIX-001",
        "tier_decision": {"declared": "T3", "suggested": "T3"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["src/hotfix.py"],
        "artifacts": {
            "incident": [".workflow/incidents/INC-001.json"],
            "test_evidence": [".workflow/test-evidence.json"],
            "review": [".workflow/review.json"],
        },
        "incidents": [".workflow/incidents/INC-001.json"],
    }
    manifest_path = workflow / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return manifest_path


def test_overdue_incident_without_retro_fails(tmp_path, project_root):
    path = _write_t3_project(
        tmp_path,
        {
            "schema_version": "1.0",
            "incident_id": "INC-001",
            "opened_at": "2026-07-20T00:00:00Z",
            "status": "open",
            "retro": None,
        },
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
        now=datetime(2026, 7, 27, tzinfo=timezone.utc),
    )
    assert not report.passed
    assert any(r.check_id == "incident.follow-up-on-time" for r in report.results)


def test_overdue_incident_with_existing_retro_passes(tmp_path, project_root):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "retro.md").write_text("# Retro", encoding="utf-8")
    path = _write_t3_project(
        tmp_path,
        {
            "schema_version": "1.0",
            "incident_id": "INC-001",
            "opened_at": "2026-07-20T00:00:00Z",
            "status": "follow-up-complete",
            "retro": "docs/retro.md",
        },
    )
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
        now=datetime(2026, 7, 27, tzinfo=timezone.utc),
    )
    assert report.passed


def test_t3_with_empty_incident_list_fails(tmp_path, project_root):
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    placeholder = workflow / "placeholder.json"
    placeholder.write_text("{}", encoding="utf-8")
    manifest = {
        "schema_version": "1.0",
        "workflow_version": "4.0.0",
        "task_id": "HOTFIX-EMPTY",
        "tier_decision": {"declared": "T3", "suggested": "T3"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["src/hotfix.py"],
        "artifacts": {
            "incident": [".workflow/placeholder.json"],
            "test_evidence": [".workflow/placeholder.json"],
            "review": [".workflow/placeholder.json"],
        },
        "incidents": [],
    }
    path = workflow / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert any(
        result.check_id == "incident.required" and not result.passed
        for result in report.results
    )


def test_t3_rejects_failed_test_evidence(tmp_path, project_root):
    path = _write_t3_project(tmp_path, {})
    evidence_path = tmp_path / ".workflow" / "test-evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    evidence["commands"][0]["outcome"] = "failed"
    evidence_path.write_text(json.dumps(evidence), encoding="utf-8")
    report = validate_workflow(
        load_policy(project_root / "config" / "workflow-policy.json"),
        load_manifest(tmp_path, path),
    )
    assert not report.passed
    assert any(
        result.check_id == "incident.test-evidence-valid" and not result.passed
        for result in report.results
    )
