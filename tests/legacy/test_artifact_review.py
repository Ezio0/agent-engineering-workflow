import json
from copy import deepcopy

import pytest

from core.legacy.artifact_review import (
    ArtifactReviewError,
    load_delivery_graph,
    reduce_verdict,
)


@pytest.fixture
def graph(project_root):
    return load_delivery_graph(project_root / "config" / "archive" / "delivery-graph.json")


@pytest.fixture
def review_policy(project_root):
    data = json.loads(
        (project_root / "config" / "workflow-policy.json").read_text(encoding="utf-8")
    )
    return data["artifact_review"]


def envelope(**overrides):
    value = {
        "schema_version": "1.0",
        "task_id": "TASK-001",
        "goal": "Deliver one bounded capability",
        "non_goals": ["Do not deploy"],
        "allowed_targets": ["core/example.py"],
        "allowed_change_kinds": ["clarification", "traceability", "testability"],
        "human_required_change_kinds": ["goal", "non-goal", "target-boundary"],
        "authorized_actions": ["documentation", "implementation"],
    }
    value.update(overrides)
    return value


def state(**overrides):
    value = {
        "schema_version": "1.0",
        "task_id": "TASK-001",
        "node": "positioning",
        "artifact": "positioning",
        "author_id": "author-agent",
        "reviewer_id": "reviewer-agent",
        "targets": ["core/example.py"],
        "revision": 0,
        "artifact_digest": "sha256:current",
        "previous_artifact_digest": None,
        "open_finding_ids": [],
    }
    value.update(overrides)
    return value


def verdict(kind="PASS", **overrides):
    value = {
        "schema_version": "1.0",
        "verdict": kind,
        "artifact": "positioning",
        "scope_changed": False,
        "change_kinds": [],
        "findings": [],
    }
    value.update(overrides)
    return value


def open_finding(finding_id="DOC-001"):
    return {
        "id": finding_id,
        "severity": "blocking",
        "evidence": "The artifact has one routine omission",
        "required_change": "Correct the documented omission",
        "verification": "Run the deterministic artifact check",
        "status": "open",
    }


def test_pass_advances_to_configured_successor(graph, review_policy):
    decision = reduce_verdict(envelope(), state(), verdict(), graph, review_policy)
    assert decision["decision"] == "ADVANCE"
    assert decision["code"] == "OK_ADVANCE"
    assert decision["next_node"] == "prd"
    assert decision["human_required"] is False
    assert decision["current_node"] == "positioning"
    assert decision["input_verdict"] == "PASS"
    assert set(decision["input_digests"]) == {"envelope", "state", "verdict"}
    assert all(
        value.startswith("sha256:") for value in decision["input_digests"].values()
    )


def test_decision_input_digests_are_deterministic_and_input_bound(
    graph, review_policy
):
    first = reduce_verdict(envelope(), state(), verdict(), graph, review_policy)
    second = reduce_verdict(envelope(), state(), verdict(), graph, review_policy)
    changed = reduce_verdict(
        envelope(goal="A different authorized goal"),
        state(),
        verdict(),
        graph,
        review_policy,
    )
    assert first == second
    assert first["input_digests"]["envelope"] != changed["input_digests"]["envelope"]


@pytest.mark.parametrize(
    "state_targets",
    [
        [],
        ["outside/example.py"],
        ["/absolute/example.py"],
        ["C:/absolute/example.py"],
        ["../escape.py"],
    ],
)
def test_missing_or_out_of_envelope_targets_fail_closed(
    graph, review_policy, state_targets
):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(), state(targets=state_targets), verdict(), graph, review_policy
        )
    assert error.value.code in {"E_INPUT", "E_SCOPE"}


def test_reviewed_target_subset_inside_envelope_advances(graph, review_policy):
    decision = reduce_verdict(
        envelope(allowed_targets=["core/example.py", "tests/test_example.py"]),
        state(targets=["tests/test_example.py"]),
        verdict(),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ADVANCE"


def test_missing_required_state_field_fails_closed(graph, review_policy):
    incomplete = state()
    del incomplete["targets"]
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(envelope(), incomplete, verdict(), graph, review_policy)
    assert error.value.code == "E_INPUT"


def test_state_and_verdict_artifact_mismatch_fails_closed(graph, review_policy):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(), state(), verdict(artifact="spec"), graph, review_policy
        )
    assert error.value.code == "E_GRAPH"


def test_unknown_input_verdict_fails_closed(graph, review_policy):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(envelope(), state(), verdict("APPROVED"), graph, review_policy)
    assert error.value.code == "E_INPUT"


def test_self_review_fails_closed(graph, review_policy):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(),
            state(reviewer_id="author-agent"),
            verdict(),
            graph,
            review_policy,
        )
    assert error.value.code == "E_INDEPENDENCE"


@pytest.mark.parametrize(
    ("author_id", "reviewer_id"),
    [
        ("actor", " actor "),
        ("Actor", "actor"),
        (" actor", "reviewer"),
        ("author", "reviewer "),
    ],
)
def test_actor_identity_variations_fail_closed(
    graph, review_policy, author_id, reviewer_id
):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(),
            state(author_id=author_id, reviewer_id=reviewer_id),
            verdict(),
            graph,
            review_policy,
        )
    assert error.value.code == "E_INDEPENDENCE"


def test_pass_with_open_blocking_finding_fails(graph, review_policy):
    finding = {
        "id": "PRD-001",
        "severity": "blocking",
        "evidence": "US-1 has no acceptance criteria",
        "required_change": "Add measurable acceptance criteria",
        "verification": "Trace US-1 to one checkbox",
        "status": "open",
    }
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(), state(), verdict(findings=[finding]), graph, review_policy
        )
    assert error.value.code == "E_FINDINGS"


def test_routine_revision_loops_on_same_node(graph, review_policy):
    decision = reduce_verdict(
        envelope(),
        state(revision=1, previous_artifact_digest="sha256:old"),
        verdict(
            "REVISE",
            change_kinds=["clarification"],
            findings=[open_finding()],
        ),
        graph,
        review_policy,
    )
    assert decision["decision"] == "REVISE"
    assert decision["next_node"] == "positioning"
    assert decision["revision"] == 2


@pytest.mark.parametrize(
    ("state_change", "expected_message"),
    [
        (
            {"revision": 3, "previous_artifact_digest": "sha256:old"},
            "revision budget",
        ),
        (
            {
                "revision": 1,
                "artifact_digest": "sha256:same",
                "previous_artifact_digest": "sha256:same",
            },
            "no artifact progress",
        ),
    ],
)
def test_non_converging_revision_escalates(
    graph, review_policy, state_change, expected_message
):
    decision = reduce_verdict(
        envelope(),
        state(**state_change),
        verdict(
            "REVISE",
            change_kinds=["clarification"],
            findings=[open_finding()],
        ),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_LOOP"
    assert expected_message in decision["message"]


def test_unchanged_revised_artifact_cannot_advance_on_pass(graph, review_policy):
    decision = reduce_verdict(
        envelope(),
        state(
            revision=1,
            artifact_digest="sha256:same",
            previous_artifact_digest="sha256:same",
        ),
        verdict("PASS"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_LOOP"
    assert decision["next_node"] == "positioning"


@pytest.mark.parametrize("change_kind", ["goal", "unrecognized-change"])
def test_material_or_unknown_change_escalates(graph, review_policy, change_kind):
    decision = reduce_verdict(
        envelope(),
        state(),
        verdict(
            "REVISE",
            scope_changed=True,
            change_kinds=[change_kind],
            findings=[open_finding()],
        ),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_SCOPE"
    assert decision["human_required"] is True


def test_globally_routine_but_envelope_disallowed_change_escalates(
    graph, review_policy
):
    decision = reduce_verdict(
        envelope(allowed_change_kinds=["traceability"]),
        state(),
        verdict(
            "REVISE",
            change_kinds=["clarification"],
            findings=[open_finding()],
        ),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_SCOPE"


def test_revise_without_open_finding_fails(graph, review_policy):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(),
            state(),
            verdict("REVISE", change_kinds=["clarification"]),
            graph,
            review_policy,
        )
    assert error.value.code == "E_FINDINGS"


def test_missing_successor_authority_escalates(graph, review_policy):
    decision = reduce_verdict(
        envelope(authorized_actions=["documentation"]),
        state(node="test-plan", artifact="test_plan"),
        verdict(artifact="test_plan"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_AUTHORITY"
    assert decision["next_node"] == "implementation"


def test_unauthorized_current_reversible_node_cannot_advance(graph, review_policy):
    decision = reduce_verdict(
        envelope(authorized_actions=["verification"]),
        state(node="implementation", artifact="implementation"),
        verdict(artifact="implementation"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_AUTHORITY"
    assert decision["next_node"] == "implementation"


def test_human_required_current_node_cannot_advance(graph, review_policy):
    decision = reduce_verdict(
        envelope(authorized_actions=["receipt"]),
        state(node="commit", artifact="commit"),
        verdict(artifact="commit"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_AUTHORITY"
    assert decision["next_node"] == "commit"


@pytest.mark.parametrize(
    "state_change",
    [
        {"revision": 1, "previous_artifact_digest": None},
        {"revision": 0, "previous_artifact_digest": "sha256:unexpected"},
        {"revision": True, "previous_artifact_digest": "sha256:old"},
    ],
)
def test_revision_state_invariants_fail_closed(
    graph, review_policy, state_change
):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(),
            state(**state_change),
            verdict(
                "REVISE",
                change_kinds=["clarification"],
                findings=[open_finding()],
            ),
            graph,
            review_policy,
        )
    assert error.value.code == "E_INPUT"


def test_boolean_revision_budget_fails_closed(graph, review_policy):
    mutated = deepcopy(review_policy)
    mutated["max_revision_cycles"] = True
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(envelope(), state(), verdict(), graph, mutated)
    assert error.value.code == "E_INPUT"


@pytest.mark.parametrize("verdict_name", ["PASS", "REVISE", "BLOCKED"])
def test_revision_above_budget_is_invalid_for_every_verdict(
    graph, review_policy, verdict_name
):
    findings = [open_finding()] if verdict_name in {"REVISE", "BLOCKED"} else []
    change_kinds = ["clarification"] if verdict_name == "REVISE" else []
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(),
            state(revision=4, previous_artifact_digest="sha256:old"),
            verdict(
                verdict_name,
                findings=findings,
                change_kinds=change_kinds,
            ),
            graph,
            review_policy,
        )
    assert error.value.code == "E_INPUT"


def test_revision_at_budget_can_converge_on_pass(graph, review_policy):
    decision = reduce_verdict(
        envelope(),
        state(revision=3, previous_artifact_digest="sha256:old"),
        verdict("PASS"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ADVANCE"


def test_revision_at_budget_cannot_revise_again(graph, review_policy):
    decision = reduce_verdict(
        envelope(),
        state(revision=3, previous_artifact_digest="sha256:old"),
        verdict(
            "REVISE",
            change_kinds=["clarification"],
            findings=[open_finding()],
        ),
        graph,
        review_policy,
    )
    assert decision["decision"] == "ESCALATE"
    assert decision["code"] == "E_LOOP"


def test_unknown_graph_node_fails_closed(graph, review_policy):
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(), state(node="missing"), verdict(), graph, review_policy
        )
    assert error.value.code == "E_GRAPH"


def test_blocked_verdict_stops_without_human_authority(graph, review_policy):
    decision = reduce_verdict(
        envelope(),
        state(),
        verdict("BLOCKED", findings=[open_finding()]),
        graph,
        review_policy,
    )
    assert decision["decision"] == "BLOCKED"
    assert decision["code"] == "E_BLOCKED"
    assert decision["next_node"] is None


def test_final_reversible_review_completes_without_none_authority(
    graph, review_policy
):
    decision = reduce_verdict(
        envelope(),
        state(node="retro", artifact="retro"),
        verdict(artifact="retro"),
        graph,
        review_policy,
    )
    assert decision["decision"] == "COMPLETE"
    assert decision["code"] == "OK_COMPLETE"
    assert decision["next_node"] is None


@pytest.mark.parametrize(
    "policy_mutation",
    [
        lambda policy: policy["allowed_verdicts"].append("APPROVED"),
        lambda policy: policy.__setitem__(
            "finding_statuses", ["pending", "resolved"]
        ),
        lambda policy: policy.__setitem__(
            "finding_severities", ["warning", "blocking"]
        ),
    ],
)
def test_unknown_policy_vocabulary_fails_closed(
    graph, review_policy, policy_mutation
):
    mutated = deepcopy(review_policy)
    policy_mutation(mutated)
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(envelope(), state(), verdict(), graph, mutated)
    assert error.value.code == "E_INPUT"


def test_commit_remains_human_required_when_policy_list_omits_it(
    graph, review_policy
):
    mutated = deepcopy(review_policy)
    mutated["irreversible_actions"].remove("commit")
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(
            envelope(authorized_actions=["review", "commit"]),
            state(node="independent-review", artifact="review"),
            verdict(artifact="review"),
            graph,
            mutated,
        )
    assert error.value.code == "E_GRAPH"


@pytest.mark.parametrize(
    "graph_mutation",
    [
        lambda graph: graph["nodes"]["complete"].__setitem__("next", "prd"),
        lambda graph: graph["nodes"]["prd"].__setitem__("terminal", True),
        lambda graph: graph["nodes"]["commit"].pop("human_authority_required"),
    ],
)
def test_malformed_graph_semantics_fail_closed(
    graph, review_policy, graph_mutation
):
    mutated = deepcopy(graph)
    graph_mutation(mutated)
    with pytest.raises(ArtifactReviewError) as error:
        reduce_verdict(envelope(), state(), verdict(), mutated, review_policy)
    assert error.value.code == "E_GRAPH"
