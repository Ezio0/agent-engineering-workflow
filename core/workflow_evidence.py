from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping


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


def create_candidate(
    project_root: Path,
    task_id: str,
    target_files: Iterable[str],
    evidence_files: Mapping[str, Path],
    policy_version: str,
) -> Dict[str, Any]:
    root = project_root.resolve()
    base_commit = _git(root, ["rev-parse", "HEAD"])
    tree_oid = _git(root, ["write-tree"])
    staged_raw = _git(root, ["diff", "--cached", "--name-only", "-z"])
    staged = sorted(path for path in staged_raw.split("\0") if path)
    if not staged:
        raise EvidenceError("candidate has no staged changes")
    targets = sorted(set(target_files))
    unexpected = sorted(set(staged) - set(targets))
    if unexpected:
        raise EvidenceError("staged paths outside target boundary: %s" % unexpected)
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
        "task_id": task_id,
        "policy_version": policy_version,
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
) -> Dict[str, Any]:
    root = project_root.resolve()
    if review.get("candidate_id") != candidate.get("candidate_id"):
        raise EvidenceError("review does not reference this candidate")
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
        "candidate_id": candidate["candidate_id"],
        "commit_sha": commit_sha,
        "tree_oid": tree_oid,
        "parent": parents[0],
        "policy_version": candidate["policy_version"],
        "verified": True,
    }


def create_review_decision(
    candidate: Mapping[str, Any],
    reviewer_role: str,
    outcome: str,
) -> Dict[str, Any]:
    allowed = {"APPROVED", "CHANGES_REQUESTED", "BLOCKED"}
    candidate_id = candidate.get("candidate_id")
    if not isinstance(candidate_id, str) or not candidate_id:
        raise EvidenceError("candidate_id is required for Review")
    if not reviewer_role:
        raise EvidenceError("reviewer role is required")
    if outcome not in allowed:
        raise EvidenceError("invalid Review outcome")
    return {
        "schema_version": "1.0",
        "candidate_id": candidate_id,
        "reviewer_role": reviewer_role,
        "outcome": outcome,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    }
