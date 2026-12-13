
"""Unit tests for sanitized security reporting."""

import pytest

from src.models import ControlResult, Status
from src.reporting import (
    generate_markdown_report,
    resource_alias,
    write_markdown_report,
)


def make_result(
    control_id="IAM-01",
    service="IAM",
    resource="123456789012",
    status=Status.PASS,
):
    """Create synthetic control results."""

    return ControlResult(
        control_id=control_id,
        title="Sensitive internal title",
        service=service,
        resource=resource,
        status=status,
        message="Sensitive internal message",
        evidence={
            "internal_data": "restricted-evidence-value",
        },
        remediation="Sensitive internal remediation",
    )


def make_report(config, results):
    return generate_markdown_report(
        config=config,
        results=results,
        run_id="synthetic-report-run",
        completed_at="2026-12-13T12:00:00+00:00",
    )


def test_report_header(config):
    report = make_report(
        config,
        [make_result()],
    )

    assert "# AWS Continuous Control Monitoring" in report
    assert "synthetic-report-run" in report
    assert "2026-12-13T12:00:00+00:00" in report


def test_summary_accuracy(config):
    results = [
        make_result(),
        make_result(
            control_id="IAM-02",
            status=Status.FAIL,
        ),
        make_result(
            control_id="IAM-03",
            status=Status.ERROR,
        ),
        make_result(
            control_id="EC2-01",
            status=Status.NA,
        ),
    ]

    report = make_report(config, results)

    assert "| Security controls | 4 |" in report
    assert "| Resource evaluations | 4 |" in report
    assert "| Passed | 1 |" in report
    assert "| Failed | 1 |" in report
    assert "| Errors | 1 |" in report
    assert "| Not applicable | 1 |" in report
    assert "| Pass rate | 33.33% |" in report


def test_all_controls_pass(config):
    report = make_report(
        config,
        [make_result()],
    )

    assert "| Pass rate | 100.00% |" in report
    assert "No failed controls were identified." in report
    assert "No evaluation errors were recorded." in report


def test_failed_control_guidance(config):
    result = make_result(
        control_id="IAM-03",
        status=Status.FAIL,
    )

    report = make_report(config, [result])

    assert "## Remediation Priorities" in report

    assert (
        "Configure the defined IAM password policy baseline."
        in report
    )


def test_error_guidance(config):
    result = make_result(
        status=Status.ERROR,
    )

    report = make_report(config, [result])

    assert "## Evaluation Errors" in report
    assert "Evaluation could not be completed." in report
    assert "| Pass rate | 0.00% |" in report


def test_all_not_applicable(config):
    result = make_result(
        status=Status.NA,
    )

    report = make_report(config, [result])

    assert "| Pass rate | N/A |" in report


def test_empty_results(config):
    report = make_report(config, [])

    assert "| Security controls | 0 |" in report
    assert "| Resource evaluations | 0 |" in report
    assert "| Pass rate | N/A |" in report


@pytest.mark.parametrize(
    "service,resource_field,expected",
    [
        ("IAM", "account_id", "AWS account"),
        (
            "CloudTrail",
            "cloudtrail_name",
            "Monitoring trail",
        ),
        (
            "S3",
            "evidence_bucket",
            "Evidence bucket",
        ),
        (
            "S3",
            "test_bucket",
            "Test bucket",
        ),
        (
            "S3",
            "cloudtrail_bucket",
            "CloudTrail bucket",
        ),
        (
            "EC2",
            "aws_region",
            "Monitored region",
        ),
    ],
)
def test_resource_aliases(
    config,
    service,
    resource_field,
    expected,
):
    result = make_result(
        service=service,
        resource=getattr(config, resource_field),
    )

    assert resource_alias(result, config) == expected


def test_unknown_bucket_alias(config):
    result = make_result(
        service="S3",
        resource="sensitive-unknown-bucket",
    )

    assert resource_alias(
        result,
        config,
    ) == "Monitored bucket"


def test_sensitive_identifiers_excluded(config):
    results = [
        make_result(
            resource=config.account_id,
        ),
        make_result(
            control_id="LOG-01",
            service="CloudTrail",
            resource=config.cloudtrail_name,
        ),
    ]

    for bucket in config.monitored_buckets:
        results.append(
            make_result(
                control_id="S3-01",
                service="S3",
                resource=bucket,
                status=Status.FAIL,
            )
        )

    report = make_report(config, results)

    sensitive_values = [
        config.account_id,
        config.cloudtrail_name,
        *config.monitored_buckets,
    ]

    for value in sensitive_values:
        assert value not in report


@pytest.mark.parametrize(
    "status",
    [
        Status.PASS,
        Status.FAIL,
        Status.ERROR,
        Status.NA,
    ],
)
def test_raw_control_data_excluded(
    config,
    status,
):
    result = make_result(status=status)

    report = make_report(config, [result])

    restricted_values = [
        result.title,
        result.message,
        result.remediation,
        "restricted-evidence-value",
        "internal_data",
    ]

    for value in restricted_values:
        assert value not in report


def test_unknown_control_sanitized(config):
    result = make_result(
        control_id="sensitive-internal-control-id",
        status=Status.FAIL,
    )

    report = make_report(config, [result])

    assert "UNKNOWN" in report
    assert "Unrecognized control" in report

    assert (
        "sensitive-internal-control-id"
        not in report
    )


def test_scope_disclaimer(config):
    report = make_report(
        config,
        [make_result()],
    )

    assert "point-in-time assessment" in report
    assert "Errors do not constitute passing controls." in report
    assert "Results do not establish SOC 2 certification." in report


def test_write_markdown_report(tmp_path):
    output_dir = tmp_path / "reports"

    content = "# Synthetic security report\n"

    path = write_markdown_report(
        content,
        output_dir,
    )

    assert path.name == "latest.md"
    assert path.exists()
    assert path.read_text() == content


def test_replace_latest_report(tmp_path):
    path = write_markdown_report(
        "Original report",
        tmp_path,
    )

    updated_path = write_markdown_report(
        "Updated report",
        tmp_path,
    )

    assert path == updated_path
    assert path.read_text() == "Updated report"
