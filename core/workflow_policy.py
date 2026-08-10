from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict


class PolicyError(ValueError):
    """Raised when workflow Policy data is missing or invalid."""


@dataclass(frozen=True)
class WorkflowPolicy:
    schema_version: str
    policy_version: str
    tiers: Dict[str, Dict[str, Any]]
    classification: Dict[str, Any]
    bilingual: Dict[str, Any]
    raw: Dict[str, Any]


def _require_mapping(data: Dict[str, Any], key: str) -> Dict[str, Any]:
    value = data.get(key)
    if not isinstance(value, dict) or not value:
        raise PolicyError("policy field %r must be a non-empty object" % key)
    return value


def load_policy(path: Path) -> WorkflowPolicy:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyError("cannot load policy: %s" % exc) from exc

    if not isinstance(data, dict):
        raise PolicyError("policy root must be an object")
    if data.get("schema_version") != "1.0":
        raise PolicyError("unsupported policy schema_version")
    policy_version = data.get("policy_version")
    if not isinstance(policy_version, str) or not policy_version:
        raise PolicyError("policy_version is required")

    tiers = _require_mapping(data, "tiers")
    if set(tiers) != {"T0", "T1", "T2", "T3"}:
        raise PolicyError("tiers must define exactly T0, T1, T2, and T3")
    for name, tier in tiers.items():
        if not isinstance(tier, dict) or tier.get("lane") not in {
            "normal",
            "emergency",
        }:
            raise PolicyError("invalid lane for %s" % name)
        required_roles = tier.get("required_roles")
        review_roles = tier.get("review_roles")
        if not isinstance(required_roles, list) or not all(
            isinstance(role, str) and role for role in required_roles
        ):
            raise PolicyError("required_roles must be a role list for %s" % name)
        if (
            not isinstance(review_roles, list)
            or not review_roles
            or not all(isinstance(role, str) and role for role in review_roles)
        ):
            raise PolicyError(
                "review_roles must be a non-empty role list for %s" % name
            )
        if not isinstance(tier.get("independent_review_required"), bool):
            raise PolicyError(
                "independent_review_required must be boolean for %s" % name
            )

    classification = _require_mapping(data, "classification")
    for key in ("direct_change_lines", "large_change_lines"):
        value = classification.get(key)
        if not isinstance(value, int) or value < 0:
            raise PolicyError("classification %s must be non-negative" % key)

    bilingual = _require_mapping(data, "bilingual")
    return WorkflowPolicy(
        schema_version=data["schema_version"],
        policy_version=policy_version,
        tiers=tiers,
        classification=classification,
        bilingual=bilingual,
        raw=data,
    )
