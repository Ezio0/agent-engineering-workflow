from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping

from .workflow_manifest import WorkflowManifest
from .workflow_policy import WorkflowPolicy


class EvidenceError(ValueError):
    """Raised when candidate or commit evidence cannot be verified."""


def _git(root: Path, args: Iterable[str], binary: bool = False):
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            check=True,
            capture_output=True,
            text=not binary,
            shell=False,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise EvidenceError("Git evidence operation failed: %s" % exc) from exc
    return result.stdout if binary else result.stdout.strip()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_id(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _verify_record_id(
    record: Mapping[str, Any], id_field: str, record_name: str
) -> str:
    record_id = record.get(id_field)
    if not isinstance(record_id, str) or not record_id:
        raise EvidenceError("%s %s is required" % (record_name, id_field))
    payload = dict(record)
    payload.pop(id_field, None)
    expected = _canonical_id(payload)
    if record_id != expected:
        raise EvidenceError(
            "%s %s does not match its payload" % (record_name, id_field)
        )
    return record_id


def _tier_policy(
    candidate: Mapping[str, Any], policy: WorkflowPolicy
) -> Mapping[str, Any]:
    tier = candidate.get("declared_tier")
    if not isinstance(tier, str) or tier not in policy.tiers:
        raise EvidenceError("candidate declared_tier is not in Policy")
    if candidate.get("policy_version") != policy.policy_version:
        raise EvidenceError("candidate policy_version does not match Policy")
    return policy.tiers[tier]


def _manifest_binding(manifest: WorkflowManifest) -> Dict[str, Any]:
    try:
        relative_path = manifest.path.relative_to(manifest.project_root).as_posix()
    except ValueError as exc:
        raise EvidenceError("Manifest must be inside the project root") from exc
    return {
        "path": relative_path,
        "sha256": _sha256_file(manifest.path),
        "task_id": manifest.task_id,
        "workflow_version": manifest.workflow_version,
        "declared_tier": manifest.tier_decision.get("declared"),
        "role_assignments": dict(sorted(manifest.roles.items())),
        "target_files": manifest.target_files,
    }


def _validate_candidate_manifest(
    candidate: Mapping[str, Any],
    manifest: WorkflowManifest,
    policy: WorkflowPolicy,
) -> Mapping[str, Any]:
    _tier_policy(candidate, policy)
    expected = _manifest_binding(manifest)
    if candidate.get("manifest_binding") != expected:
        raise EvidenceError("candidate does not match the current Manifest binding")
    if candidate.get("task_id") != manifest.task_id:
        raise EvidenceError("candidate task_id does not match Manifest")
    if candidate.get("declared_tier") != manifest.tier_decision.get("declared"):
        raise EvidenceError("candidate declared_tier does not match Manifest")
    if candidate.get("target_files") != manifest.target_files:
        raise EvidenceError("candidate target_files do not match Manifest")
    return expected


def _validate_review_authority(
    candidate: Mapping[str, Any],
    manifest: WorkflowManifest,
    reviewer_role: Any,
    reviewer_id: Any,
    policy: WorkflowPolicy,
) -> None:
    tier = _tier_policy(candidate, policy)
    allowed_roles = tier.get("review_roles")
    if not isinstance(allowed_roles, list) or not allowed_roles:
        raise EvidenceError("Policy does not define review_roles for candidate Tier")
    if reviewer_role not in allowed_roles:
        raise EvidenceError("reviewer role is not authorized by Policy")
    if not isinstance(reviewer_id, str) or not reviewer_id.strip():
        raise EvidenceError("reviewer identity is required")
    assigned_reviewer = manifest.roles.get(reviewer_role)
    if reviewer_id.strip() != assigned_reviewer:
        raise EvidenceError("reviewer identity does not match Manifest role assignment")
    implementer_id = candidate.get("implementer_id")
    if not isinstance(implementer_id, str) or not implementer_id.strip():
        raise EvidenceError("candidate implementer identity is required")
    if tier.get("independent_review_required") and (
        reviewer_id.strip().casefold() == implementer_id.strip().casefold()
    ):
        raise EvidenceError("independent reviewer must differ from implementer")


def _validate_committer_authority(
    manifest: WorkflowManifest,
    committer_id: Any,
) -> str:
    if not isinstance(committer_id, str) or not committer_id.strip():
        raise EvidenceError("committer identity is required")
    normalized = committer_id.strip()
    if normalized != manifest.roles.get("authorized-committer"):
        raise EvidenceError(
            "committer identity does not match Manifest role assignment"
        )
    return normalized


def create_candidate(
    project_root: Path,
    manifest: WorkflowManifest,
    evidence_files: Mapping[str, Path],
    policy: WorkflowPolicy,
    implementer_id: str,
) -> Dict[str, Any]:
    root = project_root.resolve()
    if manifest.project_root != root:
        raise EvidenceError("Manifest project root does not match Candidate project")
    binding = _manifest_binding(manifest)
    declared_tier = manifest.tier_decision.get("declared")
    if not isinstance(declared_tier, str) or not declared_tier:
        raise EvidenceError("declared Tier is required for Candidate")
    if declared_tier not in policy.tiers:
        raise EvidenceError("declared Tier is not in Policy")
    if manifest.workflow_version != policy.policy_version:
        raise EvidenceError("Manifest workflow version does not match Policy")
    if not isinstance(implementer_id, str) or not implementer_id.strip():
        raise EvidenceError("implementer identity is required for Candidate")
    base_commit = _git(root, ["rev-parse", "HEAD"])
    tree_oid = _git(root, ["write-tree"])
    staged_raw = _git(root, ["diff", "--cached", "--name-only", "--no-renames", "-z"])
    staged = sorted(path for path in staged_raw.split("\0") if path)
    if not staged:
        raise EvidenceError("candidate has no staged changes")
    targets = manifest.target_files
    if staged != targets:
        unexpected = sorted(set(staged) - set(targets))
        missing = sorted(set(targets) - set(staged))
        raise EvidenceError(
            "staged paths do not match target boundary: unexpected=%s missing=%s"
            % (unexpected, missing)
        )
    index_manifest = _git(root, ["show", ":%s" % binding["path"]], binary=True)
    if hashlib.sha256(index_manifest).hexdigest() != binding["sha256"]:
        raise EvidenceError("Manifest content does not match the Candidate index")
    patch = _git(
        root,
        ["diff", "--cached", "--binary", "--full-index", "--no-ext-diff", "HEAD"],
        binary=True,
    )
    try:
        object_format = _git(root, ["rev-parse", "--show-object-format"])
    except EvidenceError:
        object_format = "sha1"
    evidence = {}
    for command, path in sorted(evidence_files.items()):
        resolved = path.resolve()
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise EvidenceError("evidence path outside project root") from exc
        evidence[command] = {
            "path": str(resolved.relative_to(root)),
            "sha256": _sha256_file(resolved),
        }
    payload = {
        "schema_version": "1.0",
        "task_id": manifest.task_id,
        "policy_version": policy.policy_version,
        "declared_tier": declared_tier,
        "implementer_id": implementer_id.strip(),
        "manifest_binding": binding,
        "base_commit": base_commit,
        "git_object_format": object_format,
        "tree_oid": tree_oid,
        "target_files": targets,
        "staged_files": staged,
        "patch_sha256": hashlib.sha256(patch).hexdigest(),
        "test_evidence": evidence,
    }
    return dict(payload, candidate_id=_canonical_id(payload))


def verify_commit_receipt(
    project_root: Path,
    candidate: Mapping[str, Any],
    review: Mapping[str, Any],
    commit: str,
    policy: WorkflowPolicy,
    manifest: WorkflowManifest,
    committer_id: str,
) -> Dict[str, Any]:
    root = project_root.resolve()
    candidate_id = _verify_record_id(candidate, "candidate_id", "candidate")
    review_id = _verify_record_id(review, "review_id", "review")
    binding = _validate_candidate_manifest(candidate, manifest, policy)
    normalized_committer = _validate_committer_authority(manifest, committer_id)
    _validate_review_authority(
        candidate,
        manifest,
        review.get("reviewer_role"),
        review.get("reviewer_id"),
        policy,
    )
    if review.get("candidate_id") != candidate_id:
        raise EvidenceError("review does not reference this candidate")
    if review.get("policy_version") != policy.policy_version:
        raise EvidenceError("review policy_version does not match Policy")
    if review.get("declared_tier") != candidate.get("declared_tier"):
        raise EvidenceError("review Tier does not match candidate Tier")
    if review.get("manifest_sha256") != binding["sha256"]:
        raise EvidenceError("review Manifest binding does not match candidate")
    if review.get("outcome") != "APPROVED":
        raise EvidenceError("candidate review is not APPROVED")
    commit_sha = _git(root, ["rev-parse", "%s^{commit}" % commit])
    tree_oid = _git(root, ["show", "-s", "--format=%T", commit_sha])
    parents = _git(root, ["show", "-s", "--format=%P", commit_sha]).split()
    if parents != [candidate.get("base_commit")]:
        raise EvidenceError("commit parent does not match candidate base")
    if tree_oid != candidate.get("tree_oid"):
        raise EvidenceError("commit tree does not match approved candidate")
    return {
        "schema_version": "1.0",
        "candidate_id": candidate_id,
        "review_id": review_id,
        "commit_sha": commit_sha,
        "tree_oid": tree_oid,
        "parent": parents[0],
        "policy_version": candidate["policy_version"],
        "manifest_sha256": binding["sha256"],
        "committer_role": "authorized-committer",
        "committer_id": normalized_committer,
        "verified": True,
    }


def create_review_decision(
    candidate: Mapping[str, Any],
    manifest: WorkflowManifest,
    reviewer_role: str,
    reviewer_id: str,
    outcome: str,
    policy: WorkflowPolicy,
) -> Dict[str, Any]:
    allowed = {"APPROVED", "CHANGES_REQUESTED", "BLOCKED"}
    candidate_id = _verify_record_id(candidate, "candidate_id", "candidate")
    binding = _validate_candidate_manifest(candidate, manifest, policy)
    _validate_review_authority(candidate, manifest, reviewer_role, reviewer_id, policy)
    if outcome not in allowed:
        raise EvidenceError("invalid Review outcome")
    payload = {
        "schema_version": "1.0",
        "candidate_id": candidate_id,
        "policy_version": policy.policy_version,
        "declared_tier": candidate["declared_tier"],
        "manifest_sha256": binding["sha256"],
        "reviewer_role": reviewer_role,
        "reviewer_id": reviewer_id.strip(),
        "outcome": outcome,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    }
    return dict(payload, review_id=_canonical_id(payload))
