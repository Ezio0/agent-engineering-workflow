#!/usr/bin/env python3
# ruff: noqa: E402
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.workflow_manifest import ManifestError, load_manifest
from core.workflow_migration import MigrationError, propose_manifest
from core.workflow_classification import classify_worktree
from core.workflow_evidence import (
    EvidenceError,
    create_review_decision,
    create_candidate,
    verify_commit_receipt,
)
from core.workflow_policy import PolicyError, load_policy
from core.workflow_validation import validate_workflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manifest-driven workflow checks")
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check")
    check.add_argument("--project-root", default=".")
    check.add_argument("--manifest", default=".workflow/manifest.json")
    check.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    check.add_argument("--format", choices=("text", "json"), default="text")
    classify = subparsers.add_parser("classify")
    classify.add_argument("--project-root", default=".")
    classify.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    classify.add_argument("--format", choices=("text", "json"), default="text")

    candidate = subparsers.add_parser("candidate")
    candidate.add_argument("--project-root", default=".")
    candidate.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    candidate.add_argument("--manifest", default=".workflow/manifest.json")
    candidate.add_argument("--task-id")
    candidate.add_argument("--implementer-id", required=True)
    candidate.add_argument("--target", action="append", required=True)
    candidate.add_argument("--evidence", action="append", default=[])

    receipt = subparsers.add_parser("receipt")
    receipt.add_argument("--project-root", default=".")
    receipt.add_argument("--candidate", required=True)
    receipt.add_argument("--review", required=True)
    receipt.add_argument("--commit", required=True)
    receipt.add_argument("--manifest", default=".workflow/manifest.json")
    receipt.add_argument("--committer-id", required=True)
    receipt.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    review = subparsers.add_parser("review")
    review.add_argument("--project-root", default=".")
    review.add_argument("--candidate", required=True)
    review.add_argument("--manifest", default=".workflow/manifest.json")
    review.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    review.add_argument("--reviewer-role", required=True)
    review.add_argument("--reviewer-id", required=True)
    review.add_argument(
        "--outcome",
        choices=("APPROVED", "CHANGES_REQUESTED", "BLOCKED"),
        required=True,
    )
    migrate = subparsers.add_parser("migrate")
    migrate.add_argument("--project-root", default=".")
    migrate.add_argument(
        "--policy", default=str(REPO_ROOT / "config" / "workflow-policy.json")
    )
    migrate.add_argument("--write", action="store_true")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.project_root).resolve()
    if args.command == "classify":
        try:
            policy = load_policy(Path(args.policy))
            assessment = classify_worktree(root, policy)
        except (PolicyError, OSError, subprocess.SubprocessError) as exc:
            print("FAIL: %s" % exc)
            return 3
        payload = {
            "suggested_tier": assessment.suggested,
            "files_changed": assessment.files_changed,
            "lines_changed": assessment.lines_changed,
            "reasons": assessment.reasons,
        }
        print(
            json.dumps(payload, ensure_ascii=False, indent=2)
            if args.format == "json"
            else "%s: %s" % (assessment.suggested, ", ".join(assessment.reasons))
        )
        return 0
    if args.command == "candidate":
        try:
            policy = load_policy(Path(args.policy))
            manifest_path = Path(args.manifest)
            if not manifest_path.is_absolute():
                manifest_path = root / manifest_path
            manifest = load_manifest(root, manifest_path)
            if args.task_id and args.task_id != manifest.task_id:
                raise EvidenceError("task-id does not match Manifest")
            if sorted(set(args.target)) != manifest.target_files:
                raise EvidenceError("targets do not match Manifest target_files")
            evidence = {}
            for item in args.evidence:
                if "=" not in item:
                    raise EvidenceError("evidence must use COMMAND=PATH")
                command, value = item.split("=", 1)
                evidence[command] = root / value
            record = create_candidate(
                root,
                manifest,
                evidence,
                policy,
                args.implementer_id,
            )
        except (PolicyError, ManifestError, EvidenceError) as exc:
            print("FAIL: %s" % exc)
            return 3
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0
    if args.command == "receipt":
        try:
            policy = load_policy(Path(args.policy))
            manifest_path = Path(args.manifest)
            if not manifest_path.is_absolute():
                manifest_path = root / manifest_path
            manifest = load_manifest(root, manifest_path)
            candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
            review = json.loads(Path(args.review).read_text(encoding="utf-8"))
            record = verify_commit_receipt(
                root,
                candidate,
                review,
                args.commit,
                policy,
                manifest,
                args.committer_id,
            )
        except (
            OSError,
            json.JSONDecodeError,
            PolicyError,
            ManifestError,
            EvidenceError,
        ) as exc:
            print("FAIL: %s" % exc)
            return 3
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0
    if args.command == "review":
        try:
            policy = load_policy(Path(args.policy))
            manifest_path = Path(args.manifest)
            if not manifest_path.is_absolute():
                manifest_path = root / manifest_path
            manifest = load_manifest(root, manifest_path)
            candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
            record = create_review_decision(
                candidate,
                manifest,
                args.reviewer_role,
                args.reviewer_id,
                args.outcome,
                policy,
            )
        except (
            OSError,
            json.JSONDecodeError,
            PolicyError,
            ManifestError,
            EvidenceError,
        ) as exc:
            print("FAIL: %s" % exc)
            return 3
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0
    if args.command == "migrate":
        try:
            policy = load_policy(Path(args.policy))
            proposal = propose_manifest(root, policy)
        except (PolicyError, MigrationError) as exc:
            print("FAIL: %s" % exc)
            return 2
        encoded = json.dumps(proposal, ensure_ascii=False, indent=2) + "\n"
        if args.write:
            destination = root / ".workflow" / "manifest.json"
            if destination.exists():
                print("FAIL: manifest already exists")
                return 2
            destination.write_text(encoded, encoding="utf-8")
            print("WROTE %s" % destination)
        else:
            print(encoded, end="")
        return 0
    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = root / manifest_path
    try:
        policy = load_policy(Path(args.policy))
        manifest = load_manifest(root, manifest_path)
        assessment = classify_worktree(root, policy, manifest.target_files)
    except (PolicyError, ManifestError, OSError, subprocess.SubprocessError) as exc:
        if args.format == "json":
            print(json.dumps({"passed": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print("FAIL: %s" % exc)
        return 2

    report = validate_workflow(policy, manifest, assessment=assessment)
    if args.format == "json":
        print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    else:
        for result in report.results:
            mark = "PASS" if result.passed else "FAIL"
            print("[%s] %s: %s" % (mark, result.check_id, result.message))
        print("PASS" if report.passed else "FAIL")
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
