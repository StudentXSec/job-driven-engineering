
"""Standardized security control evaluation results."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class Status(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    NA = "N/A"


@dataclass(frozen=True)
class ControlResult:
    control_id: str
    title: str
    service: str
    resource: str
    status: Status
    message: str
    evidence: dict[str, Any] = field(default_factory=dict)
    remediation: str = ""
    evaluated_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["status"] = self.status.value
        return result
