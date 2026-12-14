"""Validate and aggregate historical security assessments."""

import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


EXPECTED_CONTROLS = {
    "IAM-01",
    "IAM-02",
    "IAM-03",
    "LOG-01",
    "S3-01",
    "S3-02",
    "S3-03",
    "S3-04",
    "NET-01",
    "EC2-01",
}

VALID_STATUSES = {"PASS", "FAIL", "ERROR", "N/A"}

RUN_ID_PATTERN = re.compile(
    r"^[0-9]{8}T[0-9]{6}Z-[a-f0-9]{32}$"
)


@dataclass(frozen=True)
class HistoryRecord:
    """Sanitized historical assessment record."""

    run_id: str
    completed_at: datetime
    controls: int
    evaluations: int
    passed: int
    failed: int
    errors: int
    not_applicable: int
    pass_rate: float | None
    failed_controls: tuple[str, ...]
    error_controls: tuple[str, ...]

    @property
    def outcome(self) -> str:
        if self.errors:
            return "ERROR"
        if self.failed:
            return "FINDINGS DETECTED"
        if not self.passed:
            return "NOT ASSESSED"
        return "PASS"


def parse_timestamp(value: str) -> datetime:
    """Require a timezone-aware assessment timestamp."""

    timestamp = datetime.fromisoformat(value)

    if timestamp.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone")

    return timestamp


def validate_assessment(document: dict) -> HistoryRecord:
    """Validate evidence structure and derive sanitized metrics."""

    if document.get("schema_version") != "1.0":
        raise ValueError("Unsupported evidence schema")

    run_id = document["run_id"]

    if not isinstance(run_id, str):
        raise ValueError("Invalid run identifier")

    if not RUN_ID_PATTERN.fullmatch(run_id):
        raise ValueError("Invalid run identifier")

    started_at = parse_timestamp(document["started_at"])
    completed_at = parse_timestamp(document["completed_at"])

    if completed_at < started_at:
        raise ValueError("Invalid assessment chronology")

    results = document["results"]

    if not isinstance(results, list) or len(results) != 18:
        raise ValueError("Unexpected resource evaluation count")

    control_ids = {result["control_id"] for result in results}

    if control_ids != EXPECTED_CONTROLS:
        raise ValueError("Unexpected security control set")

    expected_counts = {
        control_id: 3 if control_id.startswith("S3-") else 1
        for control_id in EXPECTED_CONTROLS
    }

    actual_counts = Counter(
        result["control_id"] for result in results
    )

    if actual_counts != expected_counts:
        raise ValueError("Unexpected control evaluation counts")

    evaluation_keys = set()
    statuses = Counter()

    for result in results:
        status = result["status"]

        if status not in VALID_STATUSES:
            raise ValueError("Unsupported control status")

        resource = result["resource"]

        if not isinstance(resource, str) or not resource:
            raise ValueError("Invalid resource identifier")

        key = (result["control_id"], resource)

        if key in evaluation_keys:
            raise ValueError("Duplicate resource evaluation")

        evaluation_keys.add(key)
        statuses[status] += 1

    passed = statuses["PASS"]
    failed = statuses["FAIL"]
    errors = statuses["ERROR"]
    not_applicable = statuses["N/A"]

    denominator = passed + failed + errors

    pass_rate = (
        round(passed / denominator * 100, 2)
        if denominator
        else None
    )

    failed_controls = tuple(sorted({
        result["control_id"]
        for result in results
        if result["status"] == "FAIL"
    }))

    error_controls = tuple(sorted({
        result["control_id"]
        for result in results
        if result["status"] == "ERROR"
    }))

    return HistoryRecord(
        run_id=run_id,
        completed_at=completed_at,
        controls=len(control_ids),
        evaluations=len(results),
        passed=passed,
        failed=failed,
        errors=errors,
        not_applicable=not_applicable,
        pass_rate=pass_rate,
        failed_controls=failed_controls,
        error_controls=error_controls,
    )


def aggregate_history(
    documents: list[dict],
) -> list[HistoryRecord]:
    """Reject duplicate runs and return chronological history."""

    records = []
    seen = set()

    for document in documents:
        record = validate_assessment(document)

        if record.run_id in seen:
            raise ValueError("Duplicate assessment run")

        seen.add(record.run_id)
        records.append(record)

    return sorted(
        records,
        key=lambda record: (
            record.completed_at,
            record.run_id,
        ),
    )


def format_pass_rate(rate: float | None) -> str:
    """Format a pass rate without misrepresenting missing data."""

    return f"{rate:.2f}%" if rate is not None else "N/A"


def render_history_markdown(
    records: list[HistoryRecord],
) -> str:
    """Generate a sanitized historical assessment report."""

    lines = [
        "# AWS Continuous Control Monitoring History",
        "",
        "## Executive Summary",
        "",
        f"- Verified assessment records: {len(records)}",
    ]

    if records:
        latest = records[-1]

        lines.extend([
            f"- Latest assessment: {latest.completed_at.isoformat()}",
            f"- Latest pass rate: {format_pass_rate(latest.pass_rate)}",
            f"- Latest outcome: {latest.outcome}",
        ])

    lines.extend([
        "",
        "## Assessment History",
        "",
        "| Completed | Controls | Evaluations | Pass | Fail | Error | N/A | Rate | Outcome |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])

    for record in records:
        lines.append(
            f"| {record.completed_at.isoformat()} "
            f"| {record.controls} "
            f"| {record.evaluations} "
            f"| {record.passed} "
            f"| {record.failed} "
            f"| {record.errors} "
            f"| {record.not_applicable} "
            f"| {format_pass_rate(record.pass_rate)} "
            f"| {record.outcome} |"
        )

    lines.extend([
        "",
        "## Historical Findings",
        "",
        "| Completed | Failed Controls | Evaluation Errors |",
        "|---|---|---|",
    ])

    for record in records:
        if record.failed_controls or record.error_controls:
            failures = ", ".join(record.failed_controls) or "None"
            errors = ", ".join(record.error_controls) or "None"

            lines.append(
                f"| {record.completed_at.isoformat()} "
                f"| {failures} | {errors} |"
            )

    lines.extend([
        "",
        "## Scope and Limitations",
        "",
        "- Results represent point-in-time assessments.",
        "- Only explicitly configured resources are evaluated.",
        "- Evaluation errors do not constitute passing controls.",
        "- Not-applicable results are excluded from pass rates.",
        "- AWS infrastructure identifiers are excluded.",
        "- Missing assessments do not establish compliance.",
        "- Results do not establish SOC 2 certification.",
        "",
    ])

    return "\n".join(lines)


def write_history_reports(
    records: list[HistoryRecord],
    directory: Path,
) -> tuple[Path, Path]:
    """Write sanitized Markdown and CSV history reports."""

    directory.mkdir(parents=True, exist_ok=True)

    markdown_path = directory / "history.md"
    csv_path = directory / "history.csv"

    markdown_path.write_text(
        render_history_markdown(records),
        encoding="utf-8",
    )

    with csv_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerow([
            "run_id",
            "completed_at",
            "controls",
            "evaluations",
            "passed",
            "failed",
            "errors",
            "not_applicable",
            "pass_rate",
            "outcome",
            "failed_controls",
            "error_controls",
        ])

        for record in records:
            writer.writerow([
                record.run_id,
                record.completed_at.isoformat(),
                record.controls,
                record.evaluations,
                record.passed,
                record.failed,
                record.errors,
                record.not_applicable,
                record.pass_rate,
                record.outcome,
                ";".join(record.failed_controls),
                ";".join(record.error_controls),
            ])

    return markdown_path, csv_path
