import json
from datetime import datetime, timezone

from core.workflow_manifest import load_manifest
from core.workflow_policy import load_policy
from core.workflow_validation import validate_workflow


def _write_t3_project(root, incident):
    workflow = root / ".workflow"
    incidents = workflow / "incidents"
    incidents.mkdir(parents=True)
    incident_path = incidents / "INC-001.json"
    incident_path.write_text(json.dumps(incident), encoding="utf-8")
    manifest = {
        "schema_version": "1.0",
        "workflow_version": "3.0.0",
        "task_id": "HOTFIX-001",
        "tier_decision": {"declared": "T3", "suggested": "T3"},
        "artifacts": {
            "incident": [".workflow/incidents/INC-001.json"],
            "test_evidence": [".workflow/incidents/INC-001.json"],
            "review": [".workflow/incidents/INC-001.json"]
        },
        "incidents": [".workflow/incidents/INC-001.json"]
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
