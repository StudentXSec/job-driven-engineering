
"""Generate sanitized security assessment reports."""

from pathlib import Path

from src.config import Config
from src.engine import summarize_results
from src.models import ControlResult, Status


CONTROL_TITLES = {
    "IAM-01": "Root MFA",
    "IAM-02": "Root access keys",
    "IAM-03": "IAM password policy",
    "LOG-01": "CloudTrail logging",
    "S3-01": "S3 public access protection",
    "S3-02": "S3 default encryption",
    "S3-03": "S3 bucket versioning",
    "S3-04": "S3 secure transport",
    "NET-01": "Administrative network ingress",
    "EC2-01": "Default EBS encryption",
}


REMEDIATION_GUIDANCE = {
    "IAM-01": "Enable MFA for the root account.",
    "IAM-02": "Remove root account access keys.",
    "IAM-03": "Configure the defined IAM password policy baseline.",
    "LOG-01": "Restore the required CloudTrail configuration.",
    "S3-01": "Enable all four S3 public access blocks.",
    "S3-02": "Configure approved default bucket encryption.",
    "S3-03": "Enable S3 bucket versioning.",
    "S3-04": "Enforce the required secure transport policy.",
    "NET-01": "Remove unrestricted administrative ingress.",
    "EC2-01": "Enable default EBS encryption in the monitored region.",
}


def resource_alias(
    result: ControlResult,
    config: Config,
) -> str:
    """Replace infrastructure identifiers with safe aliases."""

    if result.service == "IAM":
        return "AWS account"

    if result.service == "CloudTrail":
        return "Monitoring trail"

    if result.service == "S3":
        aliases = {
            config.evidence_bucket: "Evidence bucket",
            config.test_bucket: "Test bucket",
            config.cloudtrail_bucket: "CloudTrail bucket",
        }

        return aliases.get(
            result.resource,
            "Monitored bucket",
        )

    return "Monitored region"


def generate_markdown_report(
    config: Config,
    results: list[ControlResult],
    run_id: str,
    completed_at: str,
) -> str:
    """Generate a report without raw infrastructure identifiers."""

    summary = summarize_results(results)

    pass_rate = summary["pass_rate"]

    formatted_rate = (
        f"{pass_rate:.2f}%"
        if pass_rate is not None
        else "N/A"
    )

    lines = [
        "# AWS Continuous Control Monitoring",
        "",
        f"**Run ID:** `{run_id}`",
        f"**Completed (UTC):** {completed_at}",
        "",
        "## Executive Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Security controls | {summary['total_controls']} |",
        f"| Resource evaluations | {summary['total_evaluations']} |",
        f"| Passed | {summary['passed']} |",
        f"| Failed | {summary['failed']} |",
        f"| Errors | {summary['errors']} |",
        f"| Not applicable | {summary['not_applicable']} |",
        f"| Pass rate | {formatted_rate} |",
        "",
        "## Control Assessment",
        "",
        "| Control | Description | Resource | Status |",
        "|---|---|---|---|",
    ]

    for result in results:
        control_id = (
            result.control_id
            if result.control_id in CONTROL_TITLES
            else "UNKNOWN"
        )

        title = CONTROL_TITLES.get(
            control_id,
            "Unrecognized control",
        )

        resource = resource_alias(result, config)

        lines.append(
            f"| {control_id} | {title} | "
            f"{resource} | {result.status.value} |"
        )

    lines.extend([
        "",
        "## Remediation Priorities",
        "",
    ])

    failures = [
        result
        for result in results
        if result.status == Status.FAIL
    ]

    if failures:
        for result in failures:
            control_id = (
                result.control_id
                if result.control_id in CONTROL_TITLES
                else "UNKNOWN"
            )

            guidance = REMEDIATION_GUIDANCE.get(
                control_id,
                "Review the failed control.",
            )

            resource = resource_alias(
                result,
                config,
            )

            lines.append(
                f"- **{control_id} ({resource}):** "
                f"{guidance}"
            )
    else:
        lines.append(
            "No failed controls were identified."
        )

    lines.extend([
        "",
        "## Evaluation Errors",
        "",
    ])

    errors = [
        result
        for result in results
        if result.status == Status.ERROR
    ]

    if errors:
        for result in errors:
            control_id = (
                result.control_id
                if result.control_id in CONTROL_TITLES
                else "UNKNOWN"
            )

            resource = resource_alias(
                result,
                config,
            )

            lines.append(
                f"- **{control_id} ({resource}):** "
                "Evaluation could not be completed. "
                "Review restricted operational evidence."
            )
    else:
        lines.append(
            "No evaluation errors were recorded."
        )

    lines.extend([
        "",
        "## Scope and Limitations",
        "",
        "- Results represent a point-in-time assessment.",
        "- Only explicitly configured resources are evaluated.",
        "- Raw evidence and infrastructure identifiers are excluded.",
        "- Errors do not constitute passing controls.",
        "- Results do not establish SOC 2 certification.",
        "",
    ])

    return "\n".join(lines)


def write_markdown_report(
    report: str,
    output_dir: Path = Path("reports"),
) -> Path:
    """Persist the latest sanitized assessment report."""

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path = output_dir / "latest.md"

    report_path.write_text(
        report,
        encoding="utf-8",
    )

    return report_path
