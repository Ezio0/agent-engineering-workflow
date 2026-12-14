import json

import pytest

from core.workflow_policy import PolicyError, load_policy


def test_bundled_policy_loads(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    assert policy.policy_version == "4.0.0"
    assert set(policy.tiers) == {"T0", "T1", "T2", "T3"}
    assert policy.tiers["T3"]["lane"] == "emergency"
    assert policy.raw["commit_evidence"] == {
        "candidate_required": False,
        "receipt_required": False,
    }


def test_unknown_policy_schema_fails(tmp_path):
    path = tmp_path / "policy.json"
    path.write_text(
        json.dumps({"schema_version": "99", "policy_version": "x", "tiers": {}}),
        encoding="utf-8",
    )
    with pytest.raises(PolicyError, match="schema"):
        load_policy(path)


def test_policy_thresholds_are_data(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    assert policy.classification["large_change_lines"] > 0
    assert policy.classification["direct_change_lines"] >= 0


def test_policy_defines_review_authority(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    assert policy.tiers["T1"]["review_roles"] == ["technical-reviewer"]
    assert policy.tiers["T1"]["independent_review_required"] is True


def test_policy_defines_artifact_review_automation(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    review = policy.raw["artifact_review"]
    assert review["independent_review_required"] is True
    assert review["max_revision_cycles"] > 0
    assert "scope-expansion" in review["human_required_change_kinds"]
    assert "commit" in review["irreversible_actions"]


def test_policy_rejects_missing_review_roles(tmp_path, project_root):
    bundled = json.loads(
        (project_root / "config" / "workflow-policy.json").read_text(encoding="utf-8")
    )
    bundled["tiers"]["T1"].pop("review_roles")
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(bundled), encoding="utf-8")
    with pytest.raises(PolicyError, match="review_roles"):
        load_policy(path)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda review: review["allowed_verdicts"].append("APPROVED"),
        lambda review: review.__setitem__(
            "finding_statuses", ["pending", "resolved"]
        ),
        lambda review: review.__setitem__(
            "finding_severities", ["warning", "blocking"]
        ),
    ],
)
def test_policy_rejects_unsupported_artifact_review_vocabulary(
    tmp_path, project_root, mutation
):
    bundled = json.loads(
        (project_root / "config" / "workflow-policy.json").read_text(encoding="utf-8")
    )
    mutation(bundled["artifact_review"])
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(bundled), encoding="utf-8")
    with pytest.raises(PolicyError, match="artifact_review"):
        load_policy(path)


def test_policy_rejects_boolean_revision_budget(tmp_path, project_root):
    bundled = json.loads(
        (project_root / "config" / "workflow-policy.json").read_text(encoding="utf-8")
    )
    bundled["artifact_review"]["max_revision_cycles"] = True
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(bundled), encoding="utf-8")
    with pytest.raises(PolicyError, match="max_revision_cycles"):
        load_policy(path)


def test_policy_rejects_non_boolean_commit_evidence(tmp_path, project_root):
    bundled = json.loads(
        (project_root / "config" / "workflow-policy.json").read_text(encoding="utf-8")
    )
    bundled["commit_evidence"]["candidate_required"] = "no"
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(bundled), encoding="utf-8")
    with pytest.raises(PolicyError, match="candidate_required"):
        load_policy(path)
