from __future__ import annotations

import hashlib
import json
from pathlib import Path
from pathlib import PurePosixPath
from typing import Any, Dict, List, Mapping, Optional


class ArtifactReviewError(ValueError):
    """Raised when artifact-review evidence is invalid or unsafe."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


_SUPPORTED_PROTOCOL = {
    "allowed_verdicts": {"PASS", "REVISE", "ESCALATE", "BLOCKED"},
    "finding_severities": {"advisory", "blocking"},
    "finding_statuses": {"open", "resolved"},
}


def _fail(code: str, message: str) -> None:
    raise ArtifactReviewError(code, message)


def _require_object(value: Any, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        _fail("E_INPUT", "%s must be an object" % name)
    return value


def _require_string(record: Mapping[str, Any], key: str, name: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value:
        _fail("E_INPUT", "%s.%s must be a non-empty string" % (name, key))
    return value


def _require_string_list(record: Mapping[str, Any], key: str, name: str) -> List[str]:
    value = record.get(key)
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item for item in value
    ):
        _fail("E_INPUT", "%s.%s must be a string list" % (name, key))
    return value


def _canonical_digest(value: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _canonical_actor(record: Mapping[str, Any], key: str) -> str:
    value = _require_string(record, key, "state")
    if value != value.strip():
        _fail("E_INDEPENDENCE", "state.%s must use canonical whitespace" % key)
    return value.casefold()


def _project_targets(
    record: Mapping[str, Any], key: str, name: str, *, require_nonempty: bool
) -> List[str]:
    values = _require_string_list(record, key, name)
    if require_nonempty and not values:
        _fail("E_INPUT", "%s.%s must not be empty" % (name, key))
    if len(values) != len(set(values)):
        _fail("E_INPUT", "%s.%s must not contain duplicates" % (name, key))
    for value in values:
        path = PurePosixPath(value)
        if (
            path.is_absolute()
            or "\\" in value
            or (path.parts and path.parts[0].endswith(":"))
            or str(path) != value
            or any(part in {"", ".", ".."} for part in path.parts)
        ):
            _fail(
                "E_INPUT",
                "%s.%s contains a non-project-relative target" % (name, key),
            )
    return values


def load_delivery_graph(path: Path) -> Dict[str, Any]:
    try:
        graph = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ArtifactReviewError("E_INPUT", "cannot load graph: %s" % exc) from exc
    _validate_graph(graph)
    return graph


def _validate_graph(graph: Any) -> None:
    graph = _require_object(graph, "graph")
    if graph.get("schema_version") != "1.0":
        _fail("E_GRAPH", "unsupported graph schema_version")
    entry = _require_string(graph, "entry_node", "graph")
    nodes = graph.get("nodes")
    if not isinstance(nodes, Mapping) or not nodes:
        _fail("E_GRAPH", "graph.nodes must be a non-empty object")
    if entry not in nodes:
        _fail("E_GRAPH", "graph entry_node is unknown")
    for node_id, node in nodes.items():
        if not isinstance(node_id, str) or not node_id:
            _fail("E_GRAPH", "graph node IDs must be non-empty strings")
        node = _require_object(node, "graph.nodes.%s" % node_id)
        _require_string(node, "artifact", "graph.nodes.%s" % node_id)
        _require_string(node, "required_action", "graph.nodes.%s" % node_id)
        if not isinstance(node.get("human_authority_required"), bool):
            _fail(
                "E_GRAPH",
                "graph node %s must define human_authority_required" % node_id,
            )
        if not isinstance(node.get("terminal"), bool):
            _fail("E_GRAPH", "graph node %s must define terminal" % node_id)
        successor = node.get("next")
        if node["terminal"] and successor is not None:
            _fail("E_GRAPH", "terminal graph node %s cannot have a successor" % node_id)
        if not node["terminal"] and successor is None:
            _fail("E_GRAPH", "non-terminal graph node %s requires a successor" % node_id)
        if successor is not None and successor not in nodes:
            _fail("E_GRAPH", "graph node %s has unknown successor" % node_id)

    terminals = [node_id for node_id, node in nodes.items() if node["terminal"]]
    if len(terminals) != 1:
        _fail("E_GRAPH", "graph must define exactly one terminal node")

    visited = set()
    current: Optional[str] = entry
    while current is not None:
        if current in visited:
            _fail("E_GRAPH", "graph contains a lifecycle cycle")
        visited.add(current)
        current = nodes[current].get("next")
    unreachable = sorted(set(nodes) - visited)
    if unreachable:
        _fail("E_GRAPH", "graph has unreachable nodes: %s" % ", ".join(unreachable))


def _validate_policy(policy: Any) -> Mapping[str, Any]:
    policy = _require_object(policy, "artifact_review policy")
    if not isinstance(policy.get("independent_review_required"), bool):
        _fail("E_INPUT", "review independence policy must be boolean")
    limit = policy.get("max_revision_cycles")
    if type(limit) is not int or limit < 1:
        _fail("E_INPUT", "review revision limit must be positive")
    for key in (
        "allowed_verdicts",
        "finding_severities",
        "finding_statuses",
        "routine_change_kinds",
        "human_required_change_kinds",
        "irreversible_actions",
    ):
        _require_string_list(policy, key, "artifact_review policy")
        if len(policy[key]) != len(set(policy[key])):
            _fail("E_INPUT", "artifact_review policy %s contains duplicates" % key)
    for key, expected in _SUPPORTED_PROTOCOL.items():
        if set(policy[key]) != expected:
            _fail(
                "E_INPUT",
                "artifact_review policy %s is unsupported by the reducer" % key,
            )
    if set(policy["routine_change_kinds"]) & set(
        policy["human_required_change_kinds"]
    ):
        _fail("E_INPUT", "routine and human-required change kinds must be disjoint")
    return policy


def _validate_finding(
    finding: Any, policy: Mapping[str, Any], index: int
) -> Mapping[str, Any]:
    finding = _require_object(finding, "finding[%d]" % index)
    for key in (
        "id",
        "severity",
        "evidence",
        "required_change",
        "verification",
        "status",
    ):
        _require_string(finding, key, "finding[%d]" % index)
    if finding["severity"] not in policy["finding_severities"]:
        _fail("E_INPUT", "finding[%d] has unknown severity" % index)
    if finding["status"] not in policy["finding_statuses"]:
        _fail("E_INPUT", "finding[%d] has unknown status" % index)
    return finding


def _decision(
    decision: str,
    code: str,
    message: str,
    state: Mapping[str, Any],
    *,
    next_node: Optional[str],
    revision: Optional[int] = None,
    human_required: bool = False,
    audit: Mapping[str, Any],
) -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "task_id": state["task_id"],
        "artifact": state["artifact"],
        "decision": decision,
        "code": code,
        "message": message,
        "next_node": next_node,
        "revision": state["revision"] if revision is None else revision,
        "human_required": human_required,
        "current_node": audit["current_node"],
        "input_verdict": audit["input_verdict"],
        "input_digests": dict(audit["input_digests"]),
    }


def validate_bundle(
    envelope: Any,
    state: Any,
    verdict: Any,
    graph: Any,
    artifact_review_policy: Any,
) -> None:
    envelope = _require_object(envelope, "envelope")
    state = _require_object(state, "state")
    verdict = _require_object(verdict, "verdict")
    _validate_graph(graph)
    policy = _validate_policy(artifact_review_policy)
    irreversible_actions = set(policy["irreversible_actions"])
    for node_id, node in graph["nodes"].items():
        action_is_irreversible = node["required_action"] in irreversible_actions
        if action_is_irreversible != node["human_authority_required"]:
            _fail(
                "E_GRAPH",
                "graph node %s disagrees with irreversible-action policy" % node_id,
            )

    for name, record in (("envelope", envelope), ("state", state), ("verdict", verdict)):
        if record.get("schema_version") != "1.0":
            _fail("E_INPUT", "%s has unsupported schema_version" % name)
    for key in ("task_id", "goal"):
        _require_string(envelope, key, "envelope")
    for key in (
        "non_goals",
        "allowed_targets",
        "allowed_change_kinds",
        "human_required_change_kinds",
        "authorized_actions",
    ):
        _require_string_list(envelope, key, "envelope")
    for key in (
        "task_id",
        "node",
        "artifact",
        "artifact_digest",
    ):
        _require_string(state, key, "state")
    author_id = _canonical_actor(state, "author_id")
    reviewer_id = _canonical_actor(state, "reviewer_id")
    allowed_targets = _project_targets(
        envelope, "allowed_targets", "envelope", require_nonempty=True
    )
    reviewed_targets = _project_targets(
        state, "targets", "state", require_nonempty=True
    )
    outside_targets = sorted(set(reviewed_targets) - set(allowed_targets))
    if outside_targets:
        _fail(
            "E_SCOPE",
            "state targets exceed the Authority Envelope: %s"
            % ", ".join(outside_targets),
        )
    _require_string_list(state, "open_finding_ids", "state")
    if type(state.get("revision")) is not int or state["revision"] < 0:
        _fail("E_INPUT", "state.revision must be a non-negative integer")
    if state["revision"] > policy["max_revision_cycles"]:
        _fail("E_INPUT", "state.revision exceeds the configured revision budget")
    previous = state.get("previous_artifact_digest")
    if previous is not None and (not isinstance(previous, str) or not previous):
        _fail("E_INPUT", "state.previous_artifact_digest must be null or a string")
    if state["revision"] == 0 and previous is not None:
        _fail("E_INPUT", "initial state cannot declare a previous artifact digest")
    if state["revision"] > 0 and previous is None:
        _fail("E_INPUT", "revised state requires a previous artifact digest")

    if state["task_id"] != envelope["task_id"]:
        _fail("E_INPUT", "state task_id does not match envelope")
    nodes = graph["nodes"]
    if state["node"] not in nodes:
        _fail("E_GRAPH", "state node is not in the delivery graph")
    if state["artifact"] != nodes[state["node"]]["artifact"]:
        _fail("E_GRAPH", "state artifact does not match graph node")
    if nodes[state["node"]]["terminal"]:
        _fail("E_GRAPH", "terminal graph nodes are not reviewable artifacts")
    if policy["independent_review_required"] and author_id == reviewer_id:
        _fail("E_INDEPENDENCE", "artifact author cannot act as independent reviewer")

    verdict_name = _require_string(verdict, "verdict", "verdict")
    if verdict_name not in policy["allowed_verdicts"]:
        _fail("E_INPUT", "verdict is not allowed by policy")
    if _require_string(verdict, "artifact", "verdict") != state["artifact"]:
        _fail("E_GRAPH", "verdict artifact does not match state")
    if not isinstance(verdict.get("scope_changed"), bool):
        _fail("E_INPUT", "verdict.scope_changed must be boolean")
    _require_string_list(verdict, "change_kinds", "verdict")
    findings = verdict.get("findings")
    if not isinstance(findings, list):
        _fail("E_INPUT", "verdict.findings must be a list")
    validated_findings = [
        _validate_finding(finding, policy, index)
        for index, finding in enumerate(findings)
    ]
    ids = [finding["id"] for finding in validated_findings]
    if len(ids) != len(set(ids)):
        _fail("E_INPUT", "finding IDs must be unique")
    if verdict_name == "PASS" and (
        state["open_finding_ids"]
        or any(finding["status"] == "open" for finding in validated_findings)
    ):
        _fail("E_FINDINGS", "PASS cannot contain unresolved findings")
    if verdict_name == "REVISE" and not any(
        finding["status"] == "open" for finding in validated_findings
    ):
        _fail("E_FINDINGS", "REVISE requires at least one open finding")
    if verdict_name == "BLOCKED" and not any(
        finding["status"] == "open" for finding in validated_findings
    ):
        _fail("E_FINDINGS", "BLOCKED requires at least one open finding")


def reduce_verdict(
    envelope: Any,
    state: Any,
    verdict: Any,
    graph: Any,
    artifact_review_policy: Any,
) -> Dict[str, Any]:
    validate_bundle(envelope, state, verdict, graph, artifact_review_policy)
    policy = artifact_review_policy
    audit = {
        "current_node": state["node"],
        "input_verdict": verdict["verdict"],
        "input_digests": {
            "envelope": _canonical_digest(envelope),
            "state": _canonical_digest(state),
            "verdict": _canonical_digest(verdict),
        },
    }
    current_node = graph["nodes"][state["node"]]
    current_action = current_node["required_action"]
    if current_node["human_authority_required"] or current_action not in set(
        envelope["authorized_actions"]
    ):
        return _decision(
            "ESCALATE",
            "E_AUTHORITY",
            "current node requires separate authority: %s" % current_action,
            state,
            next_node=state["node"],
            human_required=True,
            audit=audit,
        )
    change_kinds = set(verdict["change_kinds"])
    routine = set(policy["routine_change_kinds"])
    envelope_allowed = set(envelope["allowed_change_kinds"])
    human_required = set(policy["human_required_change_kinds"])
    envelope_human = set(envelope["human_required_change_kinds"])
    outside_envelope = change_kinds - envelope_allowed
    unknown = change_kinds - routine - human_required - envelope_human
    material = change_kinds & (human_required | envelope_human)
    if verdict["scope_changed"] or material or unknown or outside_envelope:
        kinds = sorted(material | unknown | outside_envelope)
        message = "human decision required for change kinds: %s" % (
            ", ".join(kinds) if kinds else "scope-change"
        )
        return _decision(
            "ESCALATE",
            "E_SCOPE",
            message,
            state,
            next_node=state["node"],
            human_required=True,
            audit=audit,
        )

    if (
        verdict["verdict"] in {"PASS", "REVISE"}
        and state["revision"] > 0
        and state["previous_artifact_digest"] == state["artifact_digest"]
    ):
        return _decision(
            "ESCALATE",
            "E_LOOP",
            "no artifact progress after revision",
            state,
            next_node=state["node"],
            human_required=True,
            audit=audit,
        )

    if verdict["verdict"] == "ESCALATE":
        return _decision(
            "ESCALATE",
            "E_SCOPE",
            "reviewer requested a human decision",
            state,
            next_node=state["node"],
            human_required=True,
            audit=audit,
        )
    if verdict["verdict"] == "BLOCKED":
        return _decision(
            "BLOCKED",
            "E_BLOCKED",
            "reviewer blocked the artifact",
            state,
            next_node=None,
            audit=audit,
        )
    if verdict["verdict"] == "REVISE":
        if state["revision"] >= policy["max_revision_cycles"]:
            return _decision(
                "ESCALATE",
                "E_LOOP",
                "revision budget exhausted",
                state,
                next_node=state["node"],
                human_required=True,
                audit=audit,
            )
        return _decision(
            "REVISE",
            "OK_REVISE",
            "apply routine findings and request a new independent review",
            state,
            next_node=state["node"],
            revision=state["revision"] + 1,
            audit=audit,
        )

    successor = graph["nodes"][state["node"]].get("next")
    if successor is None:
        return _decision(
            "COMPLETE",
            "OK_COMPLETE",
            "delivery graph is complete",
            state,
            next_node=None,
            audit=audit,
        )
    successor_node = graph["nodes"][successor]
    if successor_node["terminal"]:
        return _decision(
            "COMPLETE",
            "OK_COMPLETE",
            "delivery graph is complete",
            state,
            next_node=None,
            audit=audit,
        )
    action = successor_node["required_action"]
    if successor_node["human_authority_required"] or action not in set(
        envelope["authorized_actions"]
    ):
        return _decision(
            "ESCALATE",
            "E_AUTHORITY",
            "next node requires separate authority: %s" % action,
            state,
            next_node=successor,
            human_required=True,
            audit=audit,
        )
    return _decision(
        "ADVANCE",
        "OK_ADVANCE",
        "artifact passed independent review",
        state,
        next_node=successor,
        audit=audit,
    )
