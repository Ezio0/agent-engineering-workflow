from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .workflow_classification import TierAssessment
from .workflow_manifest import WorkflowManifest
from .workflow_policy import WorkflowPolicy
from .workflow_types import CheckResult


@dataclass(frozen=True)
class ValidationReport:
    policy_version: str
    manifest: WorkflowManifest
    results: List[CheckResult]
    computed_suggested_tier: Optional[str] = None

    @property
    def passed(self) -> bool:
        return not any(
            not result.passed and result.severity == "error" for result in self.results
        )

    def as_dict(self) -> Dict[str, Any]:
        decision = self.manifest.tier_decision
        return {
            "schema_version": "1.0",
            "policy_version": self.policy_version,
            "task_id": self.manifest.task_id,
            "declared_tier": decision.get("declared"),
            "suggested_tier": decision.get("suggested"),
            "computed_suggested_tier": self.computed_suggested_tier,
            "manifest_path": str(self.manifest.path),
            "target_files": self.manifest.target_files,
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
    policy: WorkflowPolicy,
    manifest: WorkflowManifest,
    computed_suggested: Optional[str],
) -> List[CheckResult]:
    decision = manifest.tier_decision
    declared = decision.get("declared")
    suggested = decision.get("suggested")
    results = []
    declared_valid = declared in policy.tiers
    suggested_valid = suggested in policy.tiers
    if not declared_valid:
        return [
            CheckResult("tier.declared-valid", False, "declared Tier is not in Policy")
        ]
    if not suggested_valid:
        return [
            CheckResult(
                "tier.suggested-valid", False, "suggested Tier is not in Policy"
            )
        ]
    normal_order = {"T0": 0, "T1": 1, "T2": 2}
    computed_valid = computed_suggested is None or computed_suggested in normal_order
    results.append(
        CheckResult(
            "tier.computed-valid",
            computed_valid,
            "computed Tier is valid" if computed_valid else "computed Tier is invalid",
        )
    )
    recorded_covers_computed = True
    if suggested in normal_order and computed_suggested in normal_order:
        recorded_covers_computed = (
            normal_order[suggested] >= normal_order[computed_suggested]
        )
    results.append(
        CheckResult(
            "tier.suggested-covers-worktree",
            recorded_covers_computed,
            "Manifest suggested Tier covers the current worktree"
            if recorded_covers_computed
            else "Manifest suggested Tier is lower than current worktree classification",
        )
    )
    effective_suggested = suggested
    if suggested in normal_order and computed_suggested in normal_order:
        effective_suggested = max(
            (suggested, computed_suggested), key=normal_order.__getitem__
        )
    normal_downgrade = (
        declared in normal_order
        and effective_suggested in normal_order
        and normal_order[declared] < normal_order[effective_suggested]
    )
    emergency_downgrade = suggested == "T3" and declared != "T3"
    is_downgrade = normal_downgrade or emergency_downgrade
    approved = False
    if (
        decision.get("justification")
        and decision.get("approved_by_role") == "human-owner"
    ):
        try:
            _parse_time(decision.get("approved_at"))
            approved = True
        except ValueError:
            approved = False
    downgrade_allowed = not is_downgrade or (approved and not emergency_downgrade)
    if emergency_downgrade:
        downgrade_message = "T3 emergency work cannot be downgraded to a normal Tier"
    elif is_downgrade and not approved:
        downgrade_message = "Tier downgrade requires reason and human-owner approval"
    else:
        downgrade_message = "Tier downgrade is approved"
    results.append(
        CheckResult(
            "tier.downgrade-approved",
            downgrade_allowed,
            downgrade_message,
        )
    )
    required_roles = policy.tiers[declared].get("required_roles", [])
    for role in required_roles:
        actor = manifest.roles.get(role)
        assigned = bool(actor and not actor.startswith("REQUIRES-"))
        slug = re.sub(r"[^a-z0-9]+", "-", role.lower()).strip("-")
        results.append(
            CheckResult(
                "role.%s.assigned" % slug,
                assigned,
                "%s is assigned" % role
                if assigned
                else "%s requires a concrete actor identity" % role,
                subject=role,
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


def _normalize_heading(value: str) -> str:
    stripped = re.sub(r"^(?:§\s*)?\d+(?:\.\d+)*(?:[.)])?\s*", "", value.strip())
    return re.sub(r"[^a-z0-9]+", "-", stripped.lower()).strip("-")


def _markdown_h2_sections(content: str) -> List[Tuple[str, str]]:
    sections: List[Tuple[str, List[str]]] = []
    fence: Optional[str] = None
    for line in content.splitlines():
        stripped = line.lstrip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)[0]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            if sections:
                sections[-1][1].append(line)
            continue
        if fence is not None:
            if sections:
                sections[-1][1].append(line)
            continue
        match = re.match(r"^##(?!#)\s+(.+?)\s*#*\s*$", line)
        if match:
            sections.append((match.group(1).strip(), []))
        elif sections:
            sections[-1][1].append(line)
    return [(heading, "\n".join(body).strip()) for heading, body in sections]


def _body_size(value: str) -> int:
    return len(re.sub(r"\s+", " ", value).strip())


def _resolve_link(root: Path, value: Any) -> Optional[Path]:
    if not isinstance(value, str) or not value:
        return None
    try:
        resolved = (root / value).resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError):
        return None
    return resolved


def _load_json_object(path: Path) -> Mapping[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("JSON record must be an object")
    return data


def _validate_incidents(
    policy: WorkflowPolicy,
    manifest: WorkflowManifest,
    now: datetime,
) -> List[CheckResult]:
    results = []
    incident_policy = policy.raw.get("incident", {})
    follow_up_hours = incident_policy.get("follow_up_hours")
    if not isinstance(follow_up_hours, int) or follow_up_hours <= 0:
        return [
            CheckResult(
                "incident.policy-valid",
                False,
                "incident follow-up deadline is invalid",
            )
        ]
    has_incident = bool(manifest.incidents)
    results.append(
        CheckResult(
            "incident.required",
            has_incident,
            "T3 declares at least one incident record"
            if has_incident
            else "T3 requires a non-empty incident list",
        )
    )
    declared_incident_artifacts = set(manifest.artifacts.get("incident", []))
    linked = bool(manifest.incidents) and set(manifest.incidents).issubset(
        declared_incident_artifacts
    )
    results.append(
        CheckResult(
            "incident.manifest-linked",
            linked,
            "incident records are linked from the incident artifact"
            if linked
            else "incident records must also be declared as incident artifacts",
        )
    )
    required_fields = incident_policy.get("required_fields", [])
    allowed_statuses = incident_policy.get("statuses", [])
    passing_outcomes = incident_policy.get("passing_test_outcomes", ["passed"])
    approved_outcomes = incident_policy.get("approved_review_outcomes", ["APPROVED"])
    for path in manifest.incidents:
        try:
            data = _load_json_object(path)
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
        missing_fields = [field for field in required_fields if not data.get(field)]
        record_valid = (
            not missing_fields
            and data.get("schema_version") == "1.0"
            and data.get("status") in allowed_statuses
            and data.get("owner_role") == "human-owner"
            and data.get("reviewer_role") in policy.tiers["T3"].get("review_roles", [])
        )
        results.append(
            CheckResult(
                "incident.record-valid",
                record_valid,
                "incident record has valid required fields"
                if record_valid
                else "incident record is invalid or missing fields: %s"
                % missing_fields,
                subject=str(path),
            )
        )
        deadline = opened + timedelta(hours=follow_up_hours)
        try:
            recorded_deadline = _parse_time(data.get("follow_up_deadline"))
            deadline_valid = recorded_deadline == deadline
        except ValueError:
            deadline_valid = False
        results.append(
            CheckResult(
                "incident.deadline-valid",
                deadline_valid,
                "incident follow-up deadline matches Policy"
                if deadline_valid
                else "incident follow-up deadline is missing or does not match Policy",
                subject=str(path),
            )
        )

        incident_id = data.get("incident_id")
        evidence_path = _resolve_link(manifest.project_root, data.get("test_evidence"))
        evidence_declared = evidence_path in set(
            manifest.artifacts.get("test_evidence", [])
        )
        evidence_valid = False
        if evidence_path is not None and evidence_declared:
            try:
                evidence = _load_json_object(evidence_path)
                commands = evidence.get("commands")
                evidence_valid = (
                    evidence.get("schema_version") == "1.0"
                    and evidence.get("incident_id") == incident_id
                    and isinstance(commands, list)
                    and bool(commands)
                    and all(
                        isinstance(command, dict)
                        and isinstance(command.get("command"), str)
                        and bool(command.get("command"))
                        and command.get("outcome") in passing_outcomes
                        for command in commands
                    )
                )
            except (OSError, json.JSONDecodeError, ValueError):
                evidence_valid = False
        results.append(
            CheckResult(
                "incident.test-evidence-valid",
                evidence_valid,
                "incident test evidence is declared, linked, and passing"
                if evidence_valid
                else "incident test evidence is missing, unlinked, or invalid",
                subject=str(path),
            )
        )

        review_path = _resolve_link(manifest.project_root, data.get("review"))
        review_declared = review_path in set(manifest.artifacts.get("review", []))
        review_valid = False
        if review_path is not None and review_declared:
            try:
                review = _load_json_object(review_path)
                _parse_time(review.get("reviewed_at"))
                expected_reviewer = manifest.roles.get(data.get("reviewer_role", ""))
                owner_actor = manifest.roles.get(data.get("owner_role", ""))
                review_valid = (
                    review.get("schema_version") == "1.0"
                    and review.get("incident_id") == incident_id
                    and review.get("reviewer_role") == data.get("reviewer_role")
                    and review.get("reviewer_id") == expected_reviewer
                    and expected_reviewer != owner_actor
                    and review.get("outcome") in approved_outcomes
                )
            except (OSError, json.JSONDecodeError, ValueError):
                review_valid = False
        results.append(
            CheckResult(
                "incident.review-valid",
                review_valid,
                "incident review is declared, linked, independent, and approved"
                if review_valid
                else "incident review is missing, unlinked, or invalid",
                subject=str(path),
            )
        )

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
    assessment: Optional[TierAssessment] = None,
) -> ValidationReport:
    computed_suggested = assessment.suggested if assessment else None
    results = _validate_tier_decision(policy, manifest, computed_suggested)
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
            requirement = policy.raw.get("artifact_requirements", {}).get(kind, {})
            for path in manifest.artifacts[kind]:
                if requirement.get("format", "markdown") != "markdown":
                    continue
                content = path.read_text(encoding="utf-8")
                sections = _markdown_h2_sections(content)
                headings = [heading for heading, _ in sections]
                minimum = requirement.get("minimum_h2", 0)
                minimum_body = requirement.get("minimum_body_chars", 1)
                substantial = sum(
                    1 for _, body in sections if _body_size(body) >= minimum_body
                )
                enough = len(headings) >= minimum and substantial >= minimum
                results.append(
                    CheckResult(
                        "artifact.%s.structure" % kind,
                        enough,
                        "%s has %s headings and %s/%s substantive sections"
                        % (kind, len(headings), substantial, minimum),
                        subject=str(path),
                    )
                )
                for required_heading in requirement.get("required_headings", []):
                    required_slug = _normalize_heading(required_heading)
                    matching_sections = [
                        body
                        for heading, body in sections
                        if _normalize_heading(heading) == required_slug
                    ]
                    found = any(
                        _body_size(body) >= minimum_body for body in matching_sections
                    )
                    slug = required_slug
                    results.append(
                        CheckResult(
                            "artifact.%s.heading.%s" % (kind, slug),
                            found,
                            "%s heading %r is present with substantive content"
                            % (kind, required_heading),
                            subject=str(path),
                        )
                    )
    if declared == "T3":
        current_time = now or datetime.now(timezone.utc)
        results.extend(_validate_incidents(policy, manifest, current_time))
    return ValidationReport(
        policy.policy_version, manifest, results, computed_suggested
    )
