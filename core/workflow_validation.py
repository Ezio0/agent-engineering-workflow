from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .workflow_manifest import WorkflowManifest
from .workflow_policy import WorkflowPolicy
from .workflow_types import CheckResult


@dataclass(frozen=True)
class ValidationReport:
    policy_version: str
    manifest: WorkflowManifest
    results: List[CheckResult]

    @property
    def passed(self) -> bool:
        return not any(
            not result.passed and result.severity == "error"
            for result in self.results
        )

    def as_dict(self) -> Dict[str, Any]:
        decision = self.manifest.tier_decision
        return {
            "schema_version": "1.0",
            "policy_version": self.policy_version,
            "task_id": self.manifest.task_id,
            "declared_tier": decision.get("declared"),
            "suggested_tier": decision.get("suggested"),
            "manifest_path": str(self.manifest.path),
            "checked_artifacts": {
                key: [str(path) for path in paths]
                for key, paths in self.manifest.artifacts.items()
            },
            "gate_results": [result.as_dict() for result in self.results],
            "candidate_id": decision.get("candidate_id"),
            "commit_sha": decision.get("commit_sha"),
            "incidents": [str(path) for path in self.manifest.incidents],
            "passed": self.passed,
        }


def _validate_tier_decision(
    policy: WorkflowPolicy, manifest: WorkflowManifest
) -> List[CheckResult]:
    decision = manifest.tier_decision
    declared = decision.get("declared")
    suggested = decision.get("suggested")
    results = []
    if declared not in policy.tiers:
        return [
            CheckResult(
                "tier.declared-valid", False, "declared Tier is not in Policy"
            )
        ]
    if suggested not in policy.tiers:
        return [
            CheckResult(
                "tier.suggested-valid", False, "suggested Tier is not in Policy"
            )
        ]
    normal_order = {"T0": 0, "T1": 1, "T2": 2}
    is_downgrade = (
        declared in normal_order
        and suggested in normal_order
        and normal_order[declared] < normal_order[suggested]
    )
    approved = bool(
        decision.get("justification")
        and decision.get("approved_by_role") == "human-owner"
        and decision.get("approved_at")
    )
    results.append(
        CheckResult(
            "tier.downgrade-approved",
            not is_downgrade or approved,
            "Tier downgrade is approved"
            if not is_downgrade or approved
            else "Tier downgrade requires reason and human-owner approval",
        )
    )
    return results


def _parse_time(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("opened_at is required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _validate_incidents(
    policy: WorkflowPolicy,
    manifest: WorkflowManifest,
    now: datetime,
) -> List[CheckResult]:
    results = []
    follow_up_hours = policy.raw.get("incident", {}).get("follow_up_hours")
    if not isinstance(follow_up_hours, int) or follow_up_hours <= 0:
        return [
            CheckResult(
                "incident.policy-valid",
                False,
                "incident follow-up deadline is invalid",
            )
        ]
    for path in manifest.incidents:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            opened = _parse_time(data.get("opened_at"))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            results.append(
                CheckResult(
                    "incident.record-valid",
                    False,
                    "invalid incident record: %s" % exc,
                    subject=str(path),
                )
            )
            continue
        deadline = opened + timedelta(hours=follow_up_hours)
        retro_value = data.get("retro")
        retro_exists = False
        if isinstance(retro_value, str) and retro_value:
            retro_path = (manifest.project_root / retro_value).resolve()
            try:
                retro_path.relative_to(manifest.project_root)
                retro_exists = retro_path.is_file()
            except ValueError:
                retro_exists = False
        on_time = now <= deadline or retro_exists
        results.append(
            CheckResult(
                "incident.follow-up-on-time",
                on_time,
                "incident follow-up is within deadline or complete"
                if on_time
                else "incident is overdue and has no linked Retro",
                subject=str(path),
            )
        )
    return results


def validate_workflow(
    policy: WorkflowPolicy,
    manifest: WorkflowManifest,
    now: Optional[datetime] = None,
) -> ValidationReport:
    results = _validate_tier_decision(policy, manifest)
    compatible = manifest.workflow_version == policy.policy_version
    results.append(
        CheckResult(
            "manifest.policy-compatible",
            compatible,
            "Manifest workflow version matches Policy"
            if compatible
            else "Manifest workflow version is incompatible with Policy",
        )
    )
    declared = manifest.tier_decision.get("declared")
    tier = policy.tiers.get(declared, {})
    for kind in tier.get("required_artifacts", []):
        present = bool(manifest.artifacts.get(kind))
        results.append(
            CheckResult(
                "artifact.%s.required" % kind,
                present,
                "%s artifact is declared" % kind
                if present
                else "%s artifact is required for %s" % (kind, declared),
                subject=kind,
            )
        )
        if present:
            requirement = policy.raw.get("artifact_requirements", {}).get(
                kind, {}
            )
            for path in manifest.artifacts[kind]:
                content = path.read_text(encoding="utf-8")
                headings = []
                for line in content.splitlines():
                    match = re.match(r"^##\s+(.+)", line)
                    if match:
                        headings.append(match.group(1).strip())
                minimum = requirement.get("minimum_h2", 0)
                enough = len(headings) >= minimum
                results.append(
                    CheckResult(
                        "artifact.%s.structure" % kind,
                        enough,
                        "%s has %s/%s required top-level sections"
                        % (kind, len(headings), minimum),
                        subject=str(path),
                    )
                )
                for required_heading in requirement.get(
                    "required_headings", []
                ):
                    found = any(
                        required_heading.lower() in heading.lower()
                        for heading in headings
                    )
                    slug = re.sub(
                        r"[^a-z0-9]+", "-", required_heading.lower()
                    ).strip("-")
                    results.append(
                        CheckResult(
                            "artifact.%s.heading.%s" % (kind, slug),
                            found,
                            "%s heading %r is present"
                            % (kind, required_heading),
                            subject=str(path),
                        )
                    )
    if declared == "T3":
        current_time = now or datetime.now(timezone.utc)
        results.extend(_validate_incidents(policy, manifest, current_time))
    return ValidationReport(policy.policy_version, manifest, results)
