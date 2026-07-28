from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class CheckResult:
    check_id: str
    passed: bool
    message: str
    severity: str = "error"
    subject: Optional[str] = None
    remediation: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        return {
            "check_id": self.check_id,
            "status": "pass" if self.passed else "fail",
            "severity": self.severity,
            "subject": self.subject,
            "message": self.message,
            "remediation": self.remediation,
        }
