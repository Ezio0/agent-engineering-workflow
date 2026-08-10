import hashlib
import json
import subprocess
import sys


def _check(project_root, fixture):
    return subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "check",
            "--project-root",
            str(project_root / "examples" / fixture),
            "--format",
            "json",
        ],
        text=True,
        capture_output=True,
    )


def test_minimal_t1_fixture_passes(project_root):
    result = _check(project_root, "minimal-t1")
    assert result.returncode == 0, result.stdout + result.stderr


def test_full_t2_fixture_passes(project_root):
    result = _check(project_root, "full-t2")
    assert result.returncode == 0, result.stdout + result.stderr


def test_review_subcommand_accepts_default_project_root(tmp_path, project_root):
    example_root = project_root / "examples" / "minimal-t1"
    manifest_path = example_root / ".workflow" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    candidate = tmp_path / "candidate.json"
    manifest_binding = {
        "path": ".workflow/manifest.json",
        "sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "task_id": manifest["task_id"],
        "workflow_version": manifest["workflow_version"],
        "declared_tier": manifest["tier_decision"]["declared"],
        "role_assignments": dict(sorted(manifest["roles"].items())),
        "target_files": sorted(manifest["target_files"]),
    }
    payload = {
        "schema_version": "1.0",
        "task_id": manifest["task_id"],
        "policy_version": "3.1.0",
        "declared_tier": "T1",
        "implementer_id": "worker-1",
        "manifest_binding": manifest_binding,
        "base_commit": "base",
        "git_object_format": "sha1",
        "tree_oid": "tree",
        "target_files": manifest_binding["target_files"],
        "staged_files": manifest_binding["target_files"],
        "patch_sha256": "patch",
        "test_evidence": {},
    }
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    candidate_id = hashlib.sha256(encoded).hexdigest()
    candidate.write_text(
        json.dumps(dict(payload, candidate_id=candidate_id)), encoding="utf-8"
    )
    result = subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "review",
            "--candidate",
            str(candidate),
            "--reviewer-role",
            "technical-reviewer",
            "--reviewer-id",
            "example-independent-reviewer",
            "--outcome",
            "APPROVED",
        ],
        text=True,
        capture_output=True,
        cwd=example_root,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)["candidate_id"] == candidate_id
